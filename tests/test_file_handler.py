"""
Unit tests for FileHandler.
"""

import pytest
import pandas as pd
from pathlib import Path
from io import BytesIO
from fastapi import UploadFile

from app.utils.file_handler import FileHandler
from app.core.exceptions import DatasetValidationError, DatasetNotFoundError, FileUploadError


@pytest.fixture
def file_handler(tmp_path):
    """Create FileHandler with temporary directories."""
    upload_dir = tmp_path / "uploads"
    report_dir = tmp_path / "reports"
    return FileHandler(str(upload_dir), str(report_dir))


@pytest.fixture
def valid_csv_content():
    """Create valid CSV content."""
    df = pd.DataFrame({
        'patient_id': ['P001', 'P002'],
        'treatment_group': ['A', 'B'],
        'adverse_event': ['None', 'Headache'],
        'outcome': ['Improved', 'Stable'],
        'enrollment_date': ['2023-01-01', '2023-01-02']
    })
    return df.to_csv(index=False).encode()


@pytest.mark.asyncio
async def test_save_valid_dataset(file_handler, valid_csv_content):
    """Test saving valid dataset."""
    file = UploadFile(filename="test.csv", file=BytesIO(valid_csv_content))
    
    dataset_id, df = await file_handler.save_uploaded_dataset(file)
    
    assert dataset_id is not None
    assert len(df) == 2
    assert 'patient_id' in df.columns


@pytest.mark.asyncio
async def test_reject_non_csv_file(file_handler):
    """Test rejection of non-CSV files."""
    file = UploadFile(filename="test.txt", file=BytesIO(b"invalid"))
    
    with pytest.raises(FileUploadError, match="Only CSV files are supported"):
        await file_handler.save_uploaded_dataset(file)


@pytest.mark.asyncio
async def test_reject_missing_columns(file_handler):
    """Test rejection of CSV with missing required columns."""
    invalid_df = pd.DataFrame({
        'patient_id': ['P001'],
        'treatment_group': ['A']
        # Missing: adverse_event, outcome, enrollment_date
    })
    content = invalid_df.to_csv(index=False).encode()
    file = UploadFile(filename="test.csv", file=BytesIO(content))
    
    with pytest.raises(FileUploadError, match="Missing required columns"):
        await file_handler.save_uploaded_dataset(file)


def test_load_existing_dataset(file_handler, valid_csv_content, tmp_path):
    """Test loading existing dataset."""
    dataset_id = "test-dataset-123"
    file_path = tmp_path / "uploads" / f"{dataset_id}.csv"
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_bytes(valid_csv_content)
    
    df = file_handler.load_dataset(dataset_id)
    
    assert len(df) == 2
    assert 'patient_id' in df.columns


def test_load_nonexistent_dataset(file_handler):
    """Test loading non-existent dataset raises error."""
    with pytest.raises(DatasetNotFoundError):
        file_handler.load_dataset("nonexistent-id")


def test_save_report(file_handler):
    """Test saving report."""
    report_id = "test-report-123"
    content = b"Report content"
    
    path = file_handler.save_report(report_id, content, "docx")
    
    assert path.exists()
    assert path.read_bytes() == content


def test_get_existing_report_path(file_handler, tmp_path):
    """Test getting existing report path."""
    report_id = "test-report-456"
    file_path = tmp_path / "reports" / f"{report_id}.pdf"
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_bytes(b"PDF content")
    
    path = file_handler.get_report_path(report_id, "pdf")
    
    assert path.exists()


def test_get_nonexistent_report_path(file_handler):
    """Test getting non-existent report raises error."""
    with pytest.raises(ReportNotFoundError):
        file_handler.get_report_path("nonexistent-report", "docx")
