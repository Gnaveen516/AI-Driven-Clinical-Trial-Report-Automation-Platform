"""
Data analysis service for clinical trial datasets.
Generates statistical summaries and descriptive analytics.
"""

import pandas as pd
from typing import Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DataAnalysisService:
    """Service for analyzing clinical trial data and generating statistics."""
    
    def analyze_dataset(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Perform comprehensive analysis on clinical trial dataset.
        
        Args:
            df: Clinical trial dataframe
            
        Returns:
            Dictionary containing all statistical analyses
        """
        logger.info(f"Analyzing dataset with {len(df)} records")
        
        analysis = {
            "total_patients": self._count_patients(df),
            "treatment_groups": self._analyze_treatment_groups(df),
            "adverse_events": self._analyze_adverse_events(df),
            "outcomes": self._analyze_outcomes(df),
            "missing_data": self._analyze_missing_data(df),
            "enrollment_period": self._analyze_enrollment_period(df),
            "descriptive_stats": self._generate_descriptive_stats(df)
        }
        
        logger.info("Dataset analysis completed")
        return analysis
    
    def _count_patients(self, df: pd.DataFrame) -> int:
        """Count unique patients in dataset."""
        return df['patient_id'].nunique()
    
    def _analyze_treatment_groups(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Analyze patient distribution across treatment groups.
        
        Returns:
            Dictionary mapping treatment group to patient count
        """
        return df['treatment_group'].value_counts().to_dict()
    
    def _analyze_adverse_events(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Analyze frequency of adverse events.
        
        Returns:
            Dictionary mapping adverse event to occurrence count
        """
        # Filter out null/none values
        ae_series = df['adverse_event'].dropna()
        ae_series = ae_series[ae_series != 'None']
        
        if ae_series.empty:
            return {"No adverse events reported": 0}
        
        return ae_series.value_counts().to_dict()
    
    def _analyze_outcomes(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Analyze patient outcomes distribution.
        
        Returns:
            Dictionary mapping outcome to count
        """
        return df['outcome'].value_counts().to_dict()
    
    def _analyze_missing_data(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Identify missing data across columns.
        Note: 'None' values in adverse_event are valid (no adverse events)
        
        Returns:
            Dictionary mapping column name to missing value count
        """
        missing = df.isnull().sum()
        # Don't count 'None' as missing for adverse_event column
        if 'adverse_event' in df.columns:
            none_count = (df['adverse_event'] == 'None').sum()
            if none_count > 0:
                missing['adverse_event'] = missing['adverse_event'] - none_count
        
        return {col: int(count) for col, count in missing.items() if count > 0}
    
    def _analyze_enrollment_period(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Determine enrollment period from dates.
        
        Returns:
            Dictionary with start_date and end_date
        """
        try:
            df['enrollment_date'] = pd.to_datetime(df['enrollment_date'])
            return {
                "start_date": df['enrollment_date'].min().strftime('%Y-%m-%d'),
                "end_date": df['enrollment_date'].max().strftime('%Y-%m-%d')
            }
        except Exception as e:
            logger.warning(f"Could not parse enrollment dates: {e}")
            return {"start_date": "Unknown", "end_date": "Unknown"}
    
    def _generate_descriptive_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate descriptive statistics for numerical columns.
        
        Returns:
            Dictionary of statistical measures
        """
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) == 0:
            return {}
        
        stats = {}
        for col in numeric_cols:
            stats[col] = {
                "mean": float(df[col].mean()),
                "median": float(df[col].median()),
                "std": float(df[col].std()),
                "min": float(df[col].min()),
                "max": float(df[col].max())
            }
        
        return stats
    
    def generate_summary_text(self, analysis: Dict[str, Any]) -> str:
        """
        Generate human-readable summary from analysis.
        
        Args:
            analysis: Analysis dictionary from analyze_dataset
            
        Returns:
            Formatted summary text
        """
        summary_parts = [
            f"Total Patients: {analysis['total_patients']}",
            f"\nTreatment Groups: {', '.join([f'{k}: {v}' for k, v in analysis['treatment_groups'].items()])}",
            f"\nEnrollment Period: {analysis['enrollment_period']['start_date']} to {analysis['enrollment_period']['end_date']}",
        ]
        
        if analysis['adverse_events']:
            ae_summary = ', '.join([f'{k}: {v}' for k, v in list(analysis['adverse_events'].items())[:5]])
            summary_parts.append(f"\nTop Adverse Events: {ae_summary}")
        
        return '\n'.join(summary_parts)