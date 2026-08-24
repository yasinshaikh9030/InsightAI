"""Optional RCA presentation layer; it never performs or changes the analysis."""
import json
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)


def explain(question: str, analysis: dict) -> Optional[str]:
    """Return a concise evidence-bound explanation, or None when not configured."""
    if os.getenv("RCA_ENABLE_LLM", "false").lower() not in ("1", "true", "yes"):
        return None
    try:
        from langchain_groq import ChatGroq
        from backend.config import GROQ_API_KEY, LLM_MODEL
        key = os.getenv("RCA_LLM_API_KEY") or GROQ_API_KEY
        if not key:
            return None
        prompt = (
            "Summarize this root-cause analysis for a business user in no more than 120 words. "
            "Use only the supplied JSON. Do not invent columns, figures, correlations, or causes. "
            "Call observed values facts and label drivers as possible causes. If evidence is insufficient, say so.\n\n"
            f"Question: {question}\nEvidence JSON: {json.dumps(analysis, default=str)}"
        )
        model = os.getenv("RCA_LLM_MODEL") or LLM_MODEL
        response = ChatGroq(model=model, api_key=key, temperature=0).invoke(prompt)
        return str(response.content).strip() or None
    except Exception as exc:
        logger.warning("RCA LLM explanation unavailable: %s", exc)
        return None
