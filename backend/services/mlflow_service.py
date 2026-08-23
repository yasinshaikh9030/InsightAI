import os
import time
import json
import tempfile
from typing import Optional, Dict, Any, List
try:
    import mlflow
except ImportError as exc:
    # Tracking must never prevent the API from starting. This also keeps the
    # service available if an optional MLflow dependency is temporarily broken.
    mlflow = None
    _mlflow_import_error = exc
else:
    _mlflow_import_error = None

from backend.config import (
    MLFLOW_ARTIFACT_ROOT,
    MLFLOW_EXPERIMENT_NAME,
    MLFLOW_TRACKING_URI,
    LLM_MODEL,
)

_mlflow_initialized = False
_mlflow_enabled = False

def init_mlflow() -> bool:
    """
    Initializes MLflow tracking URI and experiment context.
    """
    global _mlflow_enabled, _mlflow_initialized
    if _mlflow_initialized:
        return _mlflow_enabled

    if mlflow is None:
        _mlflow_initialized = True
        print(f"[MLflow] Disabled because it could not be imported: {_mlflow_import_error}")
        return False

    try:
        mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
        client = mlflow.tracking.MlflowClient()
        if client.get_experiment_by_name(MLFLOW_EXPERIMENT_NAME) is None:
            client.create_experiment(
                MLFLOW_EXPERIMENT_NAME,
                artifact_location=MLFLOW_ARTIFACT_ROOT.resolve().as_uri(),
            )
        mlflow.set_experiment(MLFLOW_EXPERIMENT_NAME)
        
        # Enable LangChain autologging if supported
        try:
            mlflow.langchain.autolog()
        except Exception as ae:
            print(f"[MLflow] LangChain autolog notice: {ae}")

        _mlflow_enabled = True
        _mlflow_initialized = True
        print(f"[MLflow] Initialized tracking URI: {MLFLOW_TRACKING_URI} | Experiment: {MLFLOW_EXPERIMENT_NAME}")
    except Exception as e:
        _mlflow_initialized = True
        print(f"[MLflow] Error initializing MLflow: {e}")

    return _mlflow_enabled


def log_llm_interaction(
    query: str,
    session_id: str,
    response_text: str,
    latency: float,
    charts_count: int = 0,
    model_name: str = LLM_MODEL,
    status: str = "SUCCESS",
    error_message: Optional[str] = None
) -> None:
    """
    Logs an LLM user query, agent response, latency metrics, and artifacts to MLflow.
    """
    try:
        if not init_mlflow():
            return

        with mlflow.start_run(run_name=f"chat_{session_id[:8]}"):
            # 1. Log Parameters
            mlflow.log_param("session_id", session_id)
            mlflow.log_param("model_name", model_name)
            mlflow.log_param("status", status)

            # 2. Log Metrics
            mlflow.log_metric("latency_seconds", round(latency, 4))
            mlflow.log_metric("query_length", len(query))
            mlflow.log_metric("response_length", len(response_text))
            mlflow.log_metric("charts_count", charts_count)

            # 3. Log Tags
            mlflow.set_tag("service", "InsightAI_Backend")
            mlflow.set_tag("agent_type", "ReAct_Analytics_Agent")
            # Truncated query for quick UI filtering in tag
            mlflow.set_tag("user_query_preview", query[:100])

            if error_message:
                mlflow.set_tag("error_message", error_message)

            # 4. Save Query and Response as Text Artifacts
            with tempfile.TemporaryDirectory() as tmp_dir:
                query_path = os.path.join(tmp_dir, "user_query.txt")
                with open(query_path, "w", encoding="utf-8") as f:
                    f.write(query)

                response_path = os.path.join(tmp_dir, "agent_response.txt")
                with open(response_path, "w", encoding="utf-8") as f:
                    f.write(response_text)

                metadata_path = os.path.join(tmp_dir, "interaction_meta.json")
                meta_data = {
                    "session_id": session_id,
                    "query": query,
                    "response": response_text,
                    "latency_seconds": latency,
                    "charts_count": charts_count,
                    "model_name": model_name,
                    "status": status,
                    "error_message": error_message
                }
                with open(metadata_path, "w", encoding="utf-8") as f:
                    json.dump(meta_data, f, indent=2)

                mlflow.log_artifacts(tmp_dir, artifact_path="interaction")

    except Exception as e:
        print(f"[MLflow] Failed to log interaction: {e}")


def get_recent_interactions(limit: int = 25) -> List[Dict[str, Any]]:
    """Returns recent tracked interactions, including saved query/response artifacts."""
    if not init_mlflow() or mlflow is None:
        raise RuntimeError("MLflow tracking is unavailable. Check the server logs and tracking configuration.")

    client = mlflow.tracking.MlflowClient()
    experiment = client.get_experiment_by_name(MLFLOW_EXPERIMENT_NAME)
    if experiment is None:
        return []

    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        order_by=["attributes.start_time DESC"],
        max_results=limit,
    )
    interactions = []
    for run in runs:
        interaction: Dict[str, Any] = {
            "run_id": run.info.run_id,
            "status": run.info.status,
            "started_at": run.info.start_time,
            "metrics": dict(run.data.metrics),
            "params": dict(run.data.params),
            "tags": {
                key: value
                for key, value in run.data.tags.items()
                if key in {"service", "agent_type", "user_query_preview", "error_message"}
            },
        }
        try:
            with tempfile.TemporaryDirectory() as tmp_dir:
                metadata_path = client.download_artifacts(
                    run.info.run_id,
                    "interaction/interaction_meta.json",
                    dst_path=tmp_dir,
                )
                with open(metadata_path, "r", encoding="utf-8") as metadata_file:
                    interaction["analysis"] = json.load(metadata_file)
        except Exception as artifact_error:
            interaction["analysis"] = {
                "message": "Interaction artifact is unavailable.",
                "error": str(artifact_error),
            }
        interactions.append(interaction)

    return interactions


def get_mlflow_summary() -> Dict[str, Any]:
    """Calculates overall metrics summary from tracked MLflow runs."""
    try:
        interactions = get_recent_interactions(limit=100)
    except Exception:
        interactions = []

    total_runs = len(interactions)
    if total_runs == 0:
        return {
            "total_runs": 0,
            "success_runs": 0,
            "avg_latency": 0.0,
            "min_latency": 0.0,
            "max_latency": 0.0,
            "success_rate": 100.0,
            "model_name": LLM_MODEL,
            "experiment_name": MLFLOW_EXPERIMENT_NAME,
            "tracking_uri": MLFLOW_TRACKING_URI,
            "is_enabled": _mlflow_enabled
        }

    latencies = [
        item.get("metrics", {}).get("latency_seconds", 0.0)
        for item in interactions
        if item.get("metrics", {}).get("latency_seconds") is not None
    ]
    
    success_runs = sum(1 for item in interactions if item.get("status") in ("FINISHED", "SUCCESS"))
    avg_latency = round(sum(latencies) / len(latencies), 3) if latencies else 0.0
    min_latency = round(min(latencies), 3) if latencies else 0.0
    max_latency = round(max(latencies), 3) if latencies else 0.0
    success_rate = round((success_runs / total_runs) * 100, 1) if total_runs > 0 else 100.0

    return {
        "total_runs": total_runs,
        "success_runs": success_runs,
        "avg_latency": avg_latency,
        "min_latency": min_latency,
        "max_latency": max_latency,
        "success_rate": success_rate,
        "model_name": LLM_MODEL,
        "experiment_name": MLFLOW_EXPERIMENT_NAME,
        "tracking_uri": MLFLOW_TRACKING_URI,
        "is_enabled": True
    }
