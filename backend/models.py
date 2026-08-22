from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChartData(BaseModel):
    type: str # 'bar', 'line', 'pie', 'scatter', 'area'
    title: str
    data: List[Dict[str, Any]]
    xAxisKey: str
    yAxisKeys: List[str]
    colors: Optional[List[str]] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str
    charts: Optional[List[ChartData]] = []
    report_data: Optional[str] = None

class ColumnProfile(BaseModel):
    name: str
    type: str
    null_count: int
    null_percentage: float
    unique_count: int
    sample_values: List[Any]
    stats: Dict[str, Any]

class TableProfile(BaseModel):
    table_name: str
    row_count: int
    column_count: int
    columns: List[ColumnProfile]
    file_url: Optional[str] = None
