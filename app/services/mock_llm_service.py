"""
Mock LLM Service for testing without API costs.
"""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class MockLLMService:
    """Mock LLM service that returns template responses (completely free)."""
    
    def __init__(self, **kwargs):
        logger.info("Mock LLM Service initialized (no API calls)")
    
    def generate_clinical_report(
        self,
        analysis: Dict[str, Any],
        study_title: Optional[str] = None,
        sponsor_name: Optional[str] = None
    ) -> Dict[str, str]:
        """Generate mock clinical report sections."""
        
        return {
            "study_overview": self._generate_study_overview(analysis, study_title, sponsor_name),
            "population_summary": self._generate_population_summary(analysis),
            "safety_analysis": self._generate_safety_analysis(analysis),
            "key_observations": self._generate_key_observations(analysis)
        }
    
    def _generate_study_overview(self, analysis: Dict[str, Any], study_title: Optional[str], sponsor_name: Optional[str]) -> str:
        return f"""This clinical trial, sponsored by {sponsor_name or 'the organization'}, enrolled {analysis['total_patients']} subjects between {analysis['enrollment_period']['start_date']} and {analysis['enrollment_period']['end_date']}. The study evaluated {len(analysis['treatment_groups'])} treatment arms: {', '.join(analysis['treatment_groups'].keys())}. The primary objective was to assess safety and efficacy across the treatment groups in accordance with the study protocol."""
    
    def _generate_population_summary(self, analysis: Dict[str, Any]) -> str:
        group_text = ', '.join([f"{k} (n={v})" for k, v in analysis['treatment_groups'].items()])
        return f"""A total of {analysis['total_patients']} subjects were enrolled and randomized across treatment groups: {group_text}. Enrollment occurred from {analysis['enrollment_period']['start_date']} to {analysis['enrollment_period']['end_date']}. All subjects met the inclusion criteria and provided informed consent prior to study participation."""
    
    def _generate_safety_analysis(self, analysis: Dict[str, Any]) -> str:
        ae_count = len(analysis['adverse_events'])
        ae_text = ', '.join([f"{k} (n={v})" for k, v in list(analysis['adverse_events'].items())[:5]])
        return f"""Safety analysis revealed {ae_count} distinct adverse event types reported during the study period. The most frequently reported events included: {ae_text}. Overall outcomes showed: {', '.join([f'{k}: {v} subjects' for k, v in analysis['outcomes'].items()])}. The safety profile was consistent with the known characteristics of the study interventions."""
    
    def _generate_key_observations(self, analysis: Dict[str, Any]) -> str:
        missing = sum(analysis['missing_data'].values()) if analysis['missing_data'] else 0
        return f"""Key observations from this {analysis['total_patients']}-subject study include successful enrollment across {len(analysis['treatment_groups'])} treatment arms. Data quality was high with {missing} missing data points identified. The adverse event profile and outcome distribution provide valuable insights for ongoing safety monitoring and efficacy assessment."""
