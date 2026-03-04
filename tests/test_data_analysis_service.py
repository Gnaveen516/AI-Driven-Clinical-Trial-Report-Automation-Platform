"""
Unit tests for DataAnalysisService.
"""

import pytest
import pandas as pd
from app.services.data_analysis_service import DataAnalysisService


@pytest.fixture
def analysis_service():
    """Create DataAnalysisService instance."""
    return DataAnalysisService()


@pytest.fixture
def sample_dataframe():
    """Create sample clinical trial dataframe."""
    return pd.DataFrame({
        'patient_id': ['P001', 'P002', 'P003', 'P004', 'P005'],
        'treatment_group': ['Treatment A', 'Treatment A', 'Placebo', 'Placebo', 'Treatment B'],
        'adverse_event': ['Headache', 'None', 'Nausea', 'None', 'Dizziness'],
        'outcome': ['Improved', 'Improved', 'Stable', 'Stable', 'Improved'],
        'enrollment_date': ['2023-01-01', '2023-01-02', '2023-01-03', '2023-01-04', '2023-01-05']
    })


def test_count_patients(analysis_service, sample_dataframe):
    """Test patient counting."""
    count = analysis_service._count_patients(sample_dataframe)
    assert count == 5


def test_analyze_treatment_groups(analysis_service, sample_dataframe):
    """Test treatment group analysis."""
    groups = analysis_service._analyze_treatment_groups(sample_dataframe)
    assert groups['Treatment A'] == 2
    assert groups['Placebo'] == 2
    assert groups['Treatment B'] == 1


def test_analyze_adverse_events(analysis_service, sample_dataframe):
    """Test adverse event analysis."""
    events = analysis_service._analyze_adverse_events(sample_dataframe)
    assert 'Headache' in events
    assert 'Nausea' in events
    assert 'Dizziness' in events


def test_analyze_outcomes(analysis_service, sample_dataframe):
    """Test outcome analysis."""
    outcomes = analysis_service._analyze_outcomes(sample_dataframe)
    assert outcomes['Improved'] == 3
    assert outcomes['Stable'] == 2


def test_analyze_missing_data(analysis_service):
    """Test missing data detection."""
    df_with_missing = pd.DataFrame({
        'patient_id': ['P001', 'P002', None],
        'treatment_group': ['A', 'B', 'C'],
        'adverse_event': ['None', None, 'Headache'],
        'outcome': ['Improved', 'Stable', 'Improved'],
        'enrollment_date': ['2023-01-01', '2023-01-02', '2023-01-03']
    })
    
    missing = analysis_service._analyze_missing_data(df_with_missing)
    assert missing['patient_id'] == 1
    assert missing['adverse_event'] == 1


def test_analyze_enrollment_period(analysis_service, sample_dataframe):
    """Test enrollment period analysis."""
    period = analysis_service._analyze_enrollment_period(sample_dataframe)
    assert period['start_date'] == '2023-01-01'
    assert period['end_date'] == '2023-01-05'


def test_full_analysis(analysis_service, sample_dataframe):
    """Test complete dataset analysis."""
    analysis = analysis_service.analyze_dataset(sample_dataframe)
    
    assert 'total_patients' in analysis
    assert 'treatment_groups' in analysis
    assert 'adverse_events' in analysis
    assert 'outcomes' in analysis
    assert 'missing_data' in analysis
    assert 'enrollment_period' in analysis
    
    assert analysis['total_patients'] == 5
    assert len(analysis['treatment_groups']) == 3


def test_generate_summary_text(analysis_service, sample_dataframe):
    """Test summary text generation."""
    analysis = analysis_service.analyze_dataset(sample_dataframe)
    summary = analysis_service.generate_summary_text(analysis)
    
    assert 'Total Patients: 5' in summary
    assert 'Treatment Groups:' in summary
    assert 'Enrollment Period:' in summary
