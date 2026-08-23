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

from backend.config import MLFLOW_TRACKING_URI, MLFLOW_EXPERIMENT_NAME, LLM_MODEL

_mlflow_initialized = False

def init_mlflow() -> None:
    """
    Initializes MLflow tracking URI and experiment context.
    """
    global _mlflow_initialized
    if _mlflow_initialized:
        return

    if mlflow is None:
        _mlflow_initialized = True
        print(f"[MLflow] Disabled because it could not be imported: {_mlflow_import_error}")
        return

    try:
        mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
        mlflow.set_experiment(MLFLOW_EXPERIMENT_NAME)
        
        # Enable LangChain autologging if supported
        try:
            mlflow.langchain.autolog()
        except Exception as ae:
            print(f"[MLflow] LangChain autolog notice: {ae}")

        _mlflow_initialized = True
        print(f"[MLflow] Initialized tracking URI: {MLFLOW_TRACKING_URI} | Experiment: {MLFLOW_EXPERIMENT_NAME}")
    except Exception as e:
        print(f"[MLflow] Error initializing MLflow: {e}")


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
        init_mlflow()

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
