"""
Pydantic models for request/response validation and data structures.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, List
from datetime import datetime
from enum import Enum


class ReportFormat(str, Enum):
    """Supported report output formats."""
    DOCX = "docx"
    PDF = "pdf"


class DatasetUploadResponse(BaseModel):
    """Response model for dataset upload."""
    dataset_id: str = Field(..., description="Unique identifier for uploaded dataset")
    filename: str = Field(..., description="Original filename")
    rows: int = Field(..., description="Number of rows in dataset")
    columns: List[str] = Field(..., description="Column names")
    upload_timestamp: datetime = Field(default_factory=datetime.utcnow)
    message: str = "Dataset uploaded successfully"


class ReportGenerationRequest(BaseModel):
    """Request model for report generation."""
    dataset_id: str = Field(..., description="ID of previously uploaded dataset")
    report_format: ReportFormat = Field(default=ReportFormat.DOCX, description="Output format")
    study_title: Optional[str] = Field(None, description="Clinical study title")
    sponsor_name: Optional[str] = Field(None, description="Study sponsor organization")
    
    @validator('dataset_id')
    def validate_dataset_id(cls, v):
        if not v or len(v) < 10:
            raise ValueError("Invalid dataset_id")
        return v


class ReportGenerationResponse(BaseModel):
    """Response model for report generation."""
    report_id: str = Field(..., description="Unique report identifier")
    dataset_id: str
    format: ReportFormat
    status: str = "completed"
    generation_timestamp: datetime = Field(default_factory=datetime.utcnow)
    download_url: str = Field(..., description="Endpoint to download report")


class DatasetStatistics(BaseModel):
    """Statistical summary of clinical trial dataset."""
    total_patients: int
    treatment_groups: Dict[str, int]
    adverse_events: Dict[str, int]
    outcomes: Dict[str, int]
    missing_data: Dict[str, int]
    enrollment_period: Dict[str, str]


class ErrorResponse(BaseModel):
    """Standard error response model."""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
