"""
API endpoint tests for clinical trial automation platform.
"""

import pytest
from fastapi import status


def test_root_endpoint(client):
    """Test root endpoint returns service information."""
    response = client.get("/")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "service" in data
    assert "version" in data
    assert data["status"] == "operational"


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"


def test_upload_dataset_success(client, temp_csv_file):
    """Test successful dataset upload."""
    with open(temp_csv_file, 'rb') as f:
        response = client.post(
            "/api/v1/upload-dataset",
            files={"file": ("test_data.csv", f, "text/csv")}
        )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "dataset_id" in data
    assert data["filename"] == "test_data.csv"
    assert data["rows"] == 50
    assert "patient_id" in data["columns"]


def test_upload_invalid_file_type(client):
    """Test upload with invalid file type."""
    response = client.post(
        "/api/v1/upload-dataset",
        files={"file": ("test.txt", b"invalid content", "text/plain")}
    )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_upload_missing_columns(client):
    """Test upload with missing required columns."""
    import tempfile
    import pandas as pd
    
    # Create CSV with missing columns
    invalid_data = pd.DataFrame({
        'patient_id': ['P001', 'P002'],
        'treatment_group': ['A', 'B']
        # Missing: adverse_event, outcome, enrollment_date
    })
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        invalid_data.to_csv(f.name, index=False)
        
        with open(f.name, 'rb') as file:
            response = client.post(
                "/api/v1/upload-dataset",
                files={"file": ("invalid.csv", file, "text/csv")}
            )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Missing required columns" in response.json()["detail"]


@pytest.mark.asyncio
async def test_generate_report_invalid_dataset_id(client):
    """Test report generation with invalid dataset ID."""
    response = client.post(
        "/api/v1/generate-report",
        json={
            "dataset_id": "invalid_id_123456789",
            "report_format": "docx"
        }
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND
