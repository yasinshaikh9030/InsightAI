import html
import json
import os
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse

from backend.services.mlflow_service import get_recent_interactions, get_mlflow_summary

router = APIRouter(prefix="/api/mlflow", tags=["MLflow Tracking"])

@router.get("/summary")
async def mlflow_summary():
    """Returns aggregated metrics for API usage and LLM tracking."""
    try:
        return get_mlflow_summary()
    except Exception as e:
        return {
            "total_runs": 0,
            "success_runs": 0,
            "avg_latency": 0.0,
            "min_latency": 0.0,
            "max_latency": 0.0,
            "success_rate": 100.0,
            "model_name": "llama-3.3-70b-versatile",
            "is_enabled": False,
            "error": str(e)
        }

@router.get("/runs")
async def mlflow_recent_runs(limit: int = 30):
    """Returns recent LLM interaction runs with query, latency, and status."""
    try:
        return get_recent_interactions(limit=limit)
    except Exception as e:
        return []

def _render_dashboard(interactions: list[dict]) -> str:
    cards = []
    for interaction in interactions:
        started_at = interaction.get("started_at")
        timestamp = (
            datetime.fromtimestamp(started_at / 1000, tz=timezone.utc).isoformat()
            if started_at
            else "Unknown"
        )
        analysis = html.escape(json.dumps(interaction.get("analysis", {}), indent=2, ensure_ascii=False))
        metrics = html.escape(json.dumps(interaction.get("metrics", {}), indent=2))
        cards.append(
            f"<article><h2>{html.escape(interaction['run_id'][:12])}</h2>"
            f"<p><strong>Status:</strong> {html.escape(str(interaction['status']))} "
            f"<strong>Started:</strong> {html.escape(timestamp)}</p>"
            f"<details open><summary>Query and analysis</summary><pre>{analysis}</pre></details>"
            f"<details><summary>Metrics</summary><pre>{metrics}</pre></details></article>"
        )
    content = "".join(cards) or "<p>No MLflow interactions have been recorded yet.</p>"
    return f"""<!doctype html>
<html><head><title>InsightAI MLflow dashboard</title>
<style>body{{font-family:system-ui;max-width:1000px;margin:2rem auto;padding:0 1rem;background:#111827;color:#e5e7eb}}article{{background:#1f2937;padding:1rem;margin:1rem 0;border-radius:.5rem}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#0b1220;padding:1rem;border-radius:.25rem}}summary{{cursor:pointer;font-weight:600}}h1{{color:#fff}}</style>
</head><body><h1>InsightAI MLflow dashboard</h1><p>Recent API analyses and tracking metrics.</p>{content}</body></html>"""


@router.get("", response_class=HTMLResponse, include_in_schema=False)
async def mlflow_dashboard(token: str = Query(..., min_length=1)):
    """Protected, click-through dashboard for recent LLM interactions."""
    expected_token = os.getenv("MLFLOW_DASHBOARD_TOKEN")
    if not expected_token:
        raise HTTPException(status_code=503, detail="MLFLOW_DASHBOARD_TOKEN is not configured.")
    if token != expected_token:
        raise HTTPException(status_code=403, detail="Invalid MLflow dashboard token.")

    try:
        return HTMLResponse(
            _render_dashboard(get_recent_interactions()),
            headers={"Cache-Control": "no-store"},
        )
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
