"""
Custom exceptions for Clinical Trial Automation Platform.
"""


class ClinicalTrialAutomationError(Exception):
    """Base exception for all application errors."""
    pass


class DatasetValidationError(ClinicalTrialAutomationError):
    """Raised when dataset validation fails."""
    pass


class DatasetNotFoundError(ClinicalTrialAutomationError):
    """Raised when requested dataset is not found."""
    pass


class ReportGenerationError(ClinicalTrialAutomationError):
    """Raised when report generation fails."""
    pass


class ReportNotFoundError(ClinicalTrialAutomationError):
    """Raised when requested report is not found."""
    pass


class LLMServiceError(ClinicalTrialAutomationError):
    """Raised when LLM service encounters an error."""
    pass


class FileUploadError(ClinicalTrialAutomationError):
    """Raised when file upload fails."""
    pass
