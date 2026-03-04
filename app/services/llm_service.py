"""
LLM service for AI-powered clinical report generation.
Abstracted to support OpenAI-compatible APIs.
"""

import logging
from typing import Dict, Any, Optional
from openai import OpenAI

from app.core.exceptions import LLMServiceError

logger = logging.getLogger(__name__)


class LLMService:
    """Service for generating clinical report content using LLM."""
    
    def __init__(self, api_key: str, model: str = "gpt-4", temperature: float = 0.3, max_tokens: int = 2000):
        """
        Initialize LLM service with configuration.
        
        Args:
            api_key: OpenAI API key
            model: Model identifier
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens in response
            
        Raises:
            LLMServiceError: If API key is not configured
        """
        if not api_key:
            raise LLMServiceError("OPENAI_API_KEY must be configured")
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        logger.info(f"LLM Service initialized with model: {model}")
    
    def generate_clinical_report(
        self,
        analysis: Dict[str, Any],
        study_title: Optional[str] = None,
        sponsor_name: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Generate structured clinical report sections using LLM.
        
        Args:
            analysis: Statistical analysis from DataAnalysisService
            study_title: Optional study title
            sponsor_name: Optional sponsor organization
            
        Returns:
            Dictionary with report sections
        """
        logger.info("Generating clinical report sections with LLM")
        
        sections = {
            "study_overview": self._generate_study_overview(analysis, study_title, sponsor_name),
            "population_summary": self._generate_population_summary(analysis),
            "safety_analysis": self._generate_safety_analysis(analysis),
            "key_observations": self._generate_key_observations(analysis)
        }
        
        logger.info("Clinical report generation completed")
        return sections
    
    def _generate_study_overview(self, analysis: Dict[str, Any], study_title: Optional[str], sponsor_name: Optional[str]) -> str:
        """Generate study overview section."""
        
        prompt = f"""As a regulatory medical writer preparing an Integrated Summary of Safety (ISS) for submission to health authorities, generate a Study Overview section.

STUDY INFORMATION:
- Protocol Title: {study_title or 'Clinical Trial Study'}
- Sponsor: {sponsor_name or 'Not Specified'}
- Total Enrolled Subjects: {analysis['total_patients']}
- Study Period: {analysis['enrollment_period']['start_date']} to {analysis['enrollment_period']['end_date']}
- Treatment Arms: {', '.join([f'{k} (N={v})' for k, v in analysis['treatment_groups'].items()])}

REQUIREMENTS:
- Use third-person passive voice
- Follow ICH E3 guidelines structure
- Include study design, objectives, and enrollment summary
- Maintain regulatory-compliant language
- Length: 150-200 words
- Do not include speculative statements

Generate the Study Overview section:"""

        return self._call_llm(prompt)
    
    def _generate_population_summary(self, analysis: Dict[str, Any]) -> str:
        """Generate population summary section."""
        
        prompt = f"""As a biostatistician preparing a Clinical Study Report (CSR) per ICH E3 guidelines, generate a Subject Disposition and Demographics section.

ENROLLMENT DATA:
- Total Subjects Enrolled: {analysis['total_patients']}
- Treatment Allocation: {', '.join([f'{k}: {v} subjects' for k, v in analysis['treatment_groups'].items()])}
- Enrollment Period: {analysis['enrollment_period']['start_date']} to {analysis['enrollment_period']['end_date']}

REQUIREMENTS:
- Use precise statistical language
- Present data objectively without interpretation
- Follow regulatory reporting standards
- Include enrollment timeline and treatment distribution
- Length: 100-150 words

Generate the Subject Disposition section:"""

        return self._call_llm(prompt)
    
    def _generate_safety_analysis(self, analysis: Dict[str, Any]) -> str:
        """Generate safety analysis section."""
        
        ae_summary = ', '.join([f'{k} (n={v})' for k, v in list(analysis['adverse_events'].items())[:10]])
        outcome_summary = ', '.join([f'{k}: {v} subjects' for k, v in analysis['outcomes'].items()])
        
        prompt = f"""As a clinical safety physician preparing an Integrated Summary of Safety (ISS) for regulatory submission, generate a Safety Overview section.

SAFETY DATA:
Adverse Events Reported:
{ae_summary}

Subject Outcomes:
{outcome_summary}

REQUIREMENTS:
- Follow ICH E2A guidelines for adverse event reporting
- Use MedDRA-aligned terminology where applicable
- Present safety data objectively without causal attribution
- Include frequency and distribution of adverse events
- Describe outcome patterns
- Use cautious, evidence-based language
- Length: 150-200 words
- Avoid definitive conclusions about causality

Generate the Safety Overview section:"""

        return self._call_llm(prompt)
    
    def _generate_key_observations(self, analysis: Dict[str, Any]) -> str:
        """Generate key observations section."""
        
        missing_data_count = sum(analysis['missing_data'].values()) if analysis['missing_data'] else 0
        
        prompt = f"""As a principal investigator preparing a Clinical Study Report (CSR) summary, generate a Key Findings and Data Quality section.

STUDY METRICS:
- Total Subjects Analyzed: {analysis['total_patients']}
- Number of Treatment Arms: {len(analysis['treatment_groups'])}
- Adverse Events Documented: {len(analysis['adverse_events'])} distinct types
- Missing Data Points: {missing_data_count}
- Data Completeness: {((1 - missing_data_count / (analysis['total_patients'] * 5)) * 100):.1f}% (estimated)

REQUIREMENTS:
- Summarize notable findings objectively
- Comment on data quality and completeness
- Identify any data integrity considerations
- Use scientific, non-promotional language
- Maintain regulatory compliance tone
- Length: 100-150 words
- Avoid speculative interpretations

Generate the Key Findings section:"""

        return self._call_llm(prompt)
    
    def _call_llm(self, prompt: str) -> str:
        """
        Make API call to LLM.
        
        Args:
            prompt: Input prompt
            
        Returns:
            Generated text response
            
        Raises:
            LLMServiceError: If API call fails
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert regulatory medical writer with 15+ years of experience preparing clinical study reports for FDA, EMA, and PMDA submissions. You strictly follow ICH guidelines (E3, E2A) and use precise, objective, evidence-based language."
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
            logger.info(f"LLM response generated: {len(content)} characters")
            return content
        
        except Exception as e:
            logger.error(f"LLM API call failed: {e}")
            raise LLMServiceError(f"Failed to generate content: {str(e)}")
