"""
Free Local LLM Service using Ollama (no API key needed).
Alternative to OpenAI for testing without costs.
"""

import logging
from typing import Dict, Any, Optional
import requests

from app.core.exceptions import LLMServiceError

logger = logging.getLogger(__name__)


class LocalLLMService:
    """
    Free local LLM service using Ollama.
    
    Setup:
    1. Install Ollama: https://ollama.ai
    2. Run: ollama pull llama2
    3. Start: ollama serve
    """
    
    def __init__(self, model: str = "llama2", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        logger.info(f"Local LLM Service initialized with model: {model}")
    
    def generate_clinical_report(
        self,
        analysis: Dict[str, Any],
        study_title: Optional[str] = None,
        sponsor_name: Optional[str] = None
    ) -> Dict[str, str]:
        """Generate clinical report sections using local LLM."""
        
        logger.info("Generating clinical report with local LLM")
        
        sections = {
            "study_overview": self._generate_study_overview(analysis, study_title, sponsor_name),
            "population_summary": self._generate_population_summary(analysis),
            "safety_analysis": self._generate_safety_analysis(analysis),
            "key_observations": self._generate_key_observations(analysis)
        }
        
        return sections
    
    def _generate_study_overview(self, analysis: Dict[str, Any], study_title: Optional[str], sponsor_name: Optional[str]) -> str:
        prompt = f"""Generate a clinical trial Study Overview:

Study: {study_title or 'Clinical Trial'}
Sponsor: {sponsor_name or 'Not Specified'}
Patients: {analysis['total_patients']}
Period: {analysis['enrollment_period']['start_date']} to {analysis['enrollment_period']['end_date']}
Groups: {', '.join([f'{k} (n={v})' for k, v in analysis['treatment_groups'].items()])}

Write a professional 150-word overview."""

        return self._call_llm(prompt)
    
    def _generate_population_summary(self, analysis: Dict[str, Any]) -> str:
        prompt = f"""Generate Population Summary:

Total Patients: {analysis['total_patients']}
Treatment Groups: {analysis['treatment_groups']}
Enrollment: {analysis['enrollment_period']['start_date']} to {analysis['enrollment_period']['end_date']}

Write 100-word summary."""

        return self._call_llm(prompt)
    
    def _generate_safety_analysis(self, analysis: Dict[str, Any]) -> str:
        ae_summary = ', '.join([f'{k} (n={v})' for k, v in list(analysis['adverse_events'].items())[:10]])
        
        prompt = f"""Generate Safety Analysis:

Adverse Events: {ae_summary}
Outcomes: {', '.join([f'{k}: {v}' for k, v in analysis['outcomes'].items()])}

Write 150-word safety summary."""

        return self._call_llm(prompt)
    
    def _generate_key_observations(self, analysis: Dict[str, Any]) -> str:
        prompt = f"""Generate Key Observations:

Patients: {analysis['total_patients']}
Treatment Arms: {len(analysis['treatment_groups'])}
Adverse Events: {len(analysis['adverse_events'])}

Write 100-word observations."""

        return self._call_llm(prompt)
    
    def _call_llm(self, prompt: str) -> str:
        """Call local Ollama API."""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()["response"]
            else:
                raise LLMServiceError(f"Local LLM error: {response.status_code}")
        
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama. Is it running?")
            return "[Install Ollama and run: ollama serve]"
        except Exception as e:
            logger.error(f"Local LLM call failed: {e}")
            raise LLMServiceError(f"Failed to generate content: {str(e)}")
