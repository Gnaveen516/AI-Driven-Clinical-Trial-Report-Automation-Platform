"""
Groq API Service - FREE alternative to OpenAI with faster inference.
Get free API key from: https://console.groq.com
"""

import logging
from typing import Dict, Any, Optional
from groq import Groq

from app.core.exceptions import LLMServiceError

logger = logging.getLogger(__name__)


class GroqLLMService:
    """
    Free Groq API service (much faster than OpenAI, completely free).
    
    Setup:
    1. Get free API key: https://console.groq.com
    2. Set GROQ_API_KEY in .env
    3. Set LLM_MODEL=groq:llama-3.3-70b-versatile
    """
    
    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile", temperature: float = 0.3, max_tokens: int = 2000):
        if not api_key:
            raise LLMServiceError("GROQ_API_KEY must be configured")
        
        self.client = Groq(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        logger.info(f"Groq LLM Service initialized with model: {model}")
    
    def generate_clinical_report(
        self,
        analysis: Dict[str, Any],
        study_title: Optional[str] = None,
        sponsor_name: Optional[str] = None
    ) -> Dict[str, str]:
        """Generate clinical report sections using Groq API."""
        
        logger.info("Generating clinical report with Groq API")
        
        sections = {
            "study_overview": self._generate_study_overview(analysis, study_title, sponsor_name),
            "population_summary": self._generate_population_summary(analysis),
            "safety_analysis": self._generate_safety_analysis(analysis),
            "key_observations": self._generate_key_observations(analysis)
        }
        
        return sections
    
    def _generate_study_overview(self, analysis: Dict[str, Any], study_title: Optional[str], sponsor_name: Optional[str]) -> str:
        prompt = f"""As a regulatory medical writer, generate a Study Overview for a clinical trial report.

Study: {study_title or 'Clinical Trial'}
Sponsor: {sponsor_name or 'Not Specified'}
Patients: {analysis['total_patients']}
Period: {analysis['enrollment_period']['start_date']} to {analysis['enrollment_period']['end_date']}
Groups: {', '.join([f'{k} (n={v})' for k, v in analysis['treatment_groups'].items()])}

Write a professional 150-word overview following ICH E3 guidelines."""

        return self._call_llm(prompt)
    
    def _generate_population_summary(self, analysis: Dict[str, Any]) -> str:
        prompt = f"""Generate a Population Summary for a clinical trial report.

Total Patients: {analysis['total_patients']}
Treatment Groups: {analysis['treatment_groups']}
Enrollment: {analysis['enrollment_period']['start_date']} to {analysis['enrollment_period']['end_date']}

Write a 100-word formal summary."""

        return self._call_llm(prompt)
    
    def _generate_safety_analysis(self, analysis: Dict[str, Any]) -> str:
        ae_summary = ', '.join([f'{k} (n={v})' for k, v in list(analysis['adverse_events'].items())[:10]])
        total_patients = analysis['total_patients']
        patients_with_ae = sum(analysis['adverse_events'].values())
        patients_no_ae = total_patients - patients_with_ae
        
        prompt = f"""Generate a Safety Analysis for a clinical trial report.

Total Patients: {total_patients}
Patients with adverse events: {patients_with_ae} ({patients_with_ae/total_patients*100:.1f}%)
Patients with no adverse events: {patients_no_ae} ({patients_no_ae/total_patients*100:.1f}%)
Adverse Event Types: {ae_summary}
Outcomes: {', '.join([f'{k}: {v}' for k, v in analysis['outcomes'].items()])}

Write a 150-word safety summary following ICH E2A guidelines. Include the fact that {patients_no_ae} patients had no adverse events."""

        return self._call_llm(prompt)
    
    def _generate_key_observations(self, analysis: Dict[str, Any]) -> str:
        total_patients = analysis['total_patients']
        patients_with_ae = sum(analysis['adverse_events'].values())
        ae_types = len(analysis['adverse_events'])
        
        prompt = f"""Generate Key Observations for a clinical trial report.

Total Patients: {total_patients}
Treatment Arms: {len(analysis['treatment_groups'])}
Patients with adverse events: {patients_with_ae}
Types of adverse events: {ae_types}
Patients with no adverse events: {total_patients - patients_with_ae}

Write a 100-word observations summary. Mention that {ae_types} types of adverse events were observed in {patients_with_ae} patients."""

        return self._call_llm(prompt)
    
    def _call_llm(self, prompt: str) -> str:
        """Call Groq API."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert regulatory medical writer with 15+ years of experience preparing clinical study reports for FDA, EMA, and PMDA submissions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            content = response.choices[0].message.content.strip()
            logger.info(f"Groq response generated: {len(content)} characters")
            return content
        
        except Exception as e:
            logger.error(f"Groq API call failed: {e}")
            raise LLMServiceError(f"Failed to generate content: {str(e)}")
