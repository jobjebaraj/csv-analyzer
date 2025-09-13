"""Data models for CSV analyzer."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ColumnInfo(BaseModel):
    """Information about a CSV column."""
    
    name: str = Field(..., description="Column name")
    data_type: str = Field(..., description="Detected data type")
    null_count: int = Field(..., description="Number of null values")
    unique_count: int = Field(..., description="Number of unique values")
    sample_values: List[Any] = Field(default_factory=list, description="Sample values")


class AnalysisResult(BaseModel):
    """Result of CSV analysis."""
    
    file_path: str = Field(..., description="Path to the analyzed file")
    total_rows: int = Field(..., description="Total number of rows")
    total_columns: int = Field(..., description="Total number of columns")
    columns: List[ColumnInfo] = Field(..., description="Information about each column")
    memory_usage: Optional[str] = Field(None, description="Memory usage of the dataset")
    analysis_summary: Dict[str, Any] = Field(default_factory=dict, description="Summary statistics")