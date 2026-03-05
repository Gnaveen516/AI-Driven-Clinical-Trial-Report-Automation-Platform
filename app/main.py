"""
Main FastAPI application for Clinical Trial Report Automation Platform.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.core.logging_config import setup_logging, get_logger
from app.api.routes import router
from app.models.schemas import ErrorResponse

# Configure logging
settings = get_settings()
setup_logging(log_level=settings.LOG_LEVEL, structured=False)
logger = get_logger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise-grade AI-powered automation system for clinical trial report generation",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Templates
templates = Jinja2Templates(directory="templates")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for unhandled errors.
    
    Args:
        request: HTTP request
        exc: Exception instance
        
    Returns:
        JSON error response
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    error_response = ErrorResponse(
        error="Internal Server Error",
        detail=str(exc) if settings.DEBUG else "An unexpected error occurred"
    )
    
    return JSONResponse(
        status_code=500,
        content=error_response.model_dump()
    )


# Include API routes
app.include_router(router, prefix=settings.API_V1_PREFIX, tags=["Clinical Trial Automation"])


@app.on_event("startup")
async def startup_event():
    """Application startup event handler."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"API documentation available at: /docs")
    
    # Validate critical configuration
    if not settings.GROQ_API_KEY and not settings.LLM_MODEL.startswith(("mock", "ollama")):
        logger.warning("GROQ_API_KEY not configured - LLM features will be unavailable")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event handler."""
    logger.info(f"Shutting down {settings.APP_NAME}")


@app.get("/")
async def root():
    """
    Root endpoint with API information.
    
    Returns:
        API metadata
    """
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "documentation": "/docs",
        "dashboard": "/dashboard"
    }


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """
    Data visualization dashboard.
    """
    # Load sample data for demo
    try:
        import pandas as pd
        from app.services.data_analysis_service import DataAnalysisService
        
        # Load sample data
        df = pd.read_csv("sample_clinical_data.csv")
        analysis_service = DataAnalysisService()
        analysis = analysis_service.analyze_dataset(df)
        
        return templates.TemplateResponse(
            "dashboard.html", 
            {"request": request, "analysis": analysis}
        )
    except Exception as e:
        return templates.TemplateResponse(
            "dashboard.html", 
            {"request": request, "analysis": None}
        )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
