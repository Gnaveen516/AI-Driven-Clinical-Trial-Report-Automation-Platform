"""
API route handlers for clinical trial automation platform.
"""

import logging
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import FileResponse
from typing import Dict

from app.models.schemas import (
    DatasetUploadResponse,
    ReportGenerationRequest,
    ReportGenerationResponse,
    ErrorResponse
)
from app.core.config import get_settings, Settings
from app.core.exceptions import (
    DatasetValidationError,
    DatasetNotFoundError,
    FileUploadError,
    ReportGenerationError,
    ReportNotFoundError,
    LLMServiceError
)
from app.utils.file_handler import FileHandler
from app.services.data_analysis_service import DataAnalysisService
from app.services.llm_service import LLMService
from app.services.report_service import ReportService

logger = logging.getLogger(__name__)

router = APIRouter()


def get_file_handler(settings: Settings = Depends(get_settings)) -> FileHandler:
    """Dependency for file handler."""
    return FileHandler(settings.UPLOAD_DIR, settings.REPORT_DIR)


def get_data_analysis_service() -> DataAnalysisService:
    """Dependency for data analysis service."""
    return DataAnalysisService()


def get_llm_service(settings: Settings = Depends(get_settings)) -> LLMService:
    """Dependency for LLM service."""
    try:
        # Check if using mock service
        if settings.LLM_MODEL == "mock":
            from app.services.mock_llm_service import MockLLMService
            logger.info("Using Mock LLM Service (free, no API)")
            return MockLLMService()
        
        # Check if using Groq (FREE)
        if settings.LLM_MODEL.startswith("groq:"):
            from app.services.groq_llm_service import GroqLLMService
            model_name = settings.LLM_MODEL.split(":")[1]
            api_key = getattr(settings, 'GROQ_API_KEY', None)
            logger.info(f"Using Groq LLM Service: {model_name}")
            return GroqLLMService(api_key=api_key, model=model_name)
        
        # Check if using local Ollama
        if settings.LLM_MODEL.startswith("ollama:"):
            from app.services.local_llm_service import LocalLLMService
            model_name = settings.LLM_MODEL.split(":")[1]
            logger.info(f"Using Local LLM Service: {model_name}")
            return LocalLLMService(model=model_name)
        
        # Use OpenAI (fallback, requires API key)
        if not settings.GROQ_API_KEY:
            raise LLMServiceError("GROQ_API_KEY not configured. Please set it in .env file")
        
        return LLMService(
            api_key=settings.GROQ_API_KEY,
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            max_tokens=settings.LLM_MAX_TOKENS
        )
    except LLMServiceError as e:
        logger.error(f"Failed to initialize LLM service: {e}")
        raise HTTPException(status_code=503, detail="AI service unavailable")


def get_report_service() -> ReportService:
    """Dependency for report service."""
    return ReportService()


@router.post("/upload-dataset", response_model=DatasetUploadResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    file_handler: FileHandler = Depends(get_file_handler)
) -> DatasetUploadResponse:
    """
    Upload and validate clinical trial dataset.
    
    Args:
        file: CSV file containing clinical trial data
        
    Returns:
        Upload confirmation with dataset metadata
    """
    logger.info(f"Received dataset upload: {file.filename}")
    
    try:
        dataset_id, df = await file_handler.save_uploaded_dataset(file)
        
        return DatasetUploadResponse(
            dataset_id=dataset_id,
            filename=file.filename,
            rows=len(df),
            columns=df.columns.tolist()
        )
    
    except (FileUploadError, DatasetValidationError) as e:
        logger.error(f"Dataset upload failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error during upload: {e}")
        raise HTTPException(status_code=500, detail="Upload failed")


@router.post("/generate-report", response_model=ReportGenerationResponse)
async def generate_report(
    request: ReportGenerationRequest,
    file_handler: FileHandler = Depends(get_file_handler),
    analysis_service: DataAnalysisService = Depends(get_data_analysis_service),
    llm_service: LLMService = Depends(get_llm_service),
    report_service: ReportService = Depends(get_report_service),
    settings: Settings = Depends(get_settings)
) -> ReportGenerationResponse:
    """
    Generate clinical trial summary report from uploaded dataset.
    
    Args:
        request: Report generation parameters
        
    Returns:
        Report metadata with download URL
    """
    logger.info(f"Generating report for dataset: {request.dataset_id}")
    
    try:
        df = file_handler.load_dataset(request.dataset_id)
        analysis = analysis_service.analyze_dataset(df)
        
        sections = llm_service.generate_clinical_report(
            analysis=analysis,
            study_title=request.study_title,
            sponsor_name=request.sponsor_name
        )
        
        report_id = str(uuid.uuid4())
        
        if request.report_format.value == "docx":
            report_bytes = report_service.generate_docx_report(
                sections=sections,
                analysis=analysis,
                study_title=request.study_title or "Clinical Trial Summary Report",
                sponsor_name=request.sponsor_name or "Not Specified"
            )
        else:
            report_bytes = report_service.generate_pdf_report(
                sections=sections,
                analysis=analysis,
                study_title=request.study_title or "Clinical Trial Summary Report",
                sponsor_name=request.sponsor_name or "Not Specified"
            )
        
        file_handler.save_report(report_id, report_bytes, request.report_format.value)
        logger.info(f"Report generated successfully: {report_id}")
        
        return ReportGenerationResponse(
            report_id=report_id,
            dataset_id=request.dataset_id,
            format=request.report_format,
            download_url=f"{settings.API_V1_PREFIX}/download-report/{report_id}?format={request.report_format.value}"
        )
    
    except DatasetNotFoundError as e:
        logger.error(f"Dataset not found: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except LLMServiceError as e:
        logger.error(f"LLM service error: {e}")
        raise HTTPException(status_code=503, detail="AI service unavailable")
    except Exception as e:
        logger.error(f"Report generation failed: {e}")
        raise HTTPException(status_code=500, detail="Report generation failed")


@router.get("/download-report/{report_id}")
async def download_report(
    report_id: str,
    format: str = "docx",
    file_handler: FileHandler = Depends(get_file_handler)
) -> FileResponse:
    """
    Download generated clinical trial report.
    
    Args:
        report_id: Unique report identifier
        format: File format (docx or pdf)
        
    Returns:
        Report file
    """
    logger.info(f"Downloading report: {report_id}.{format}")
    
    try:
        report_path = file_handler.get_report_path(report_id, format)
        
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document" if format == "docx" else "application/pdf"
        
        return FileResponse(
            path=report_path,
            media_type=media_type,
            filename=f"clinical_trial_report_{report_id}.{format}"
        )
    
    except ReportNotFoundError as e:
        logger.error(f"Report not found: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Report download failed: {e}")
        raise HTTPException(status_code=500, detail="Download failed")


@router.get("/health")
async def health_check() -> Dict[str, str]:
    """
    Health check endpoint.
    
    Returns:
        Service status
    """
    return {"status": "healthy", "service": "Clinical Trial Automation Platform"}
