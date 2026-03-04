"""
Unit tests for LLMService.
"""

import pytest
from unittest.mock import Mock, patch
from app.services.llm_service import LLMService
from app.core.exceptions import LLMServiceError


def test_llm_service_initialization():
    """Test LLM service initialization with valid API key."""
    service = LLMService(api_key="test-key", model="gpt-4")
    
    assert service.model == "gpt-4"
    assert service.temperature == 0.3
    assert service.max_tokens == 2000


def test_llm_service_initialization_without_api_key():
    """Test LLM service raises error without API key."""
    with pytest.raises(LLMServiceError, match="OPENAI_API_KEY must be configured"):
        LLMService(api_key=None)


@patch('app.services.llm_service.OpenAI')
def test_generate_clinical_report(mock_openai):
    """Test clinical report generation."""
    # Mock OpenAI response
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = [Mock(message=Mock(content="Generated content"))]
    mock_client.chat.completions.create.return_value = mock_response
    mock_openai.return_value = mock_client
    
    service = LLMService(api_key="test-key")
    
    analysis = {
        'total_patients': 50,
        'treatment_groups': {'Treatment A': 25, 'Placebo': 25},
        'adverse_events': {'Headache': 10, 'Nausea': 5},
        'outcomes': {'Improved': 40, 'Stable': 10},
        'missing_data': {},
        'enrollment_period': {'start_date': '2023-01-01', 'end_date': '2023-03-01'}
    }
    
    sections = service.generate_clinical_report(analysis, "Test Study", "Test Sponsor")
    
    assert 'study_overview' in sections
    assert 'population_summary' in sections
    assert 'safety_analysis' in sections
    assert 'key_observations' in sections


@patch('app.services.llm_service.OpenAI')
def test_llm_api_call_failure(mock_openai):
    """Test LLM service handles API failures."""
    mock_client = Mock()
    mock_client.chat.completions.create.side_effect = Exception("API Error")
    mock_openai.return_value = mock_client
    
    service = LLMService(api_key="test-key")
    
    analysis = {
        'total_patients': 50,
        'treatment_groups': {'Treatment A': 25},
        'adverse_events': {},
        'outcomes': {},
        'missing_data': {},
        'enrollment_period': {'start_date': '2023-01-01', 'end_date': '2023-03-01'}
    }
    
    with pytest.raises(LLMServiceError):
        service.generate_clinical_report(analysis)
