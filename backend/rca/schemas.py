from typing import Any, Optional
from pydantic import BaseModel, Field


class RCARequest(BaseModel):
    dataset_id: str = Field(..., min_length=1, description="Existing uploaded CSV table name")
    question: str = Field(..., min_length=3, max_length=1000)


class RCAResponse(BaseModel):
    question: str
    dataset_id: str
    available_columns: list[str]
    analysis_scope: str
    result_type: str = "root_cause"
    performance_change: dict[str, Any]
    root_causes: list[dict[str, Any]]
    evidence: list[dict[str, Any]]
    recommendations: list[object]
    narrative: Optional[str] = None
    analysis_notes: list[str] = []
