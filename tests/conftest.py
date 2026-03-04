"""
Pytest configuration and shared fixtures for testing.
"""

import pytest
import pandas as pd
from fastapi.testclient import TestClient
from pathlib import Path
import tempfile
import shutil

from app.main import app
from app.core.config import Settings, get_settings


@pytest.fixture
def test_settings():
    """Override settings for testing."""
    return Settings(
        DEBUG=True,
        OPENAI_API_KEY="test_key",
        UPLOAD_DIR="test_data/uploads",
        REPORT_DIR="test_data/reports",
        LOG_LEVEL="DEBUG"
    )


@pytest.fixture
def client(test_settings):
    """FastAPI test client."""
    app.dependency_overrides[get_settings] = lambda: test_settings
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_clinical_data():
    """Generate sample clinical trial dataset."""
    data = {
        'patient_id': [f'P{i:03d}' for i in range(1, 51)],
        'treatment_group': ['Treatment A'] * 25 + ['Placebo'] * 25,
        'adverse_event': ['Headache'] * 10 + ['Nausea'] * 8 + ['None'] * 32,
        'outcome': ['Improved'] * 35 + ['Stable'] * 10 + ['Worsened'] * 5,
        'enrollment_date': pd.date_range('2023-01-01', periods=50, freq='D')
    }
    return pd.DataFrame(data)


@pytest.fixture
def temp_csv_file(sample_clinical_data):
    """Create temporary CSV file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        sample_clinical_data.to_csv(f.name, index=False)
        yield f.name
    
    Path(f.name).unlink(missing_ok=True)


@pytest.fixture(autouse=True)
def cleanup_test_data():
    """Cleanup test data directories after each test."""
    yield
    
    test_dirs = ['test_data/uploads', 'test_data/reports']
    for dir_path in test_dirs:
        if Path(dir_path).exists():
            shutil.rmtree(dir_path)
