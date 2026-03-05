"""
File handling utilities for dataset uploads and report storage.
"""

import uuid
import pandas as pd
from pathlib import Path
from typing import Tuple
from fastapi import UploadFile
import logging

from app.core.exceptions import (
    DatasetValidationError,
    DatasetNotFoundError,
    FileUploadError,
    ReportNotFoundError
)

logger = logging.getLogger(__name__)


class FileHandler:
    """Handles file operations for clinical trial datasets and reports."""
    
    REQUIRED_COLUMNS = [
        "patient_id",
        "treatment_group",
        "adverse_event",
        "outcome",
        "enrollment_date"
    ]
    
    def __init__(self, upload_dir: str, report_dir: str):
        """
        Initialize file handler with storage directories.
        
        Args:
            upload_dir: Directory for uploaded datasets
            report_dir: Directory for generated reports
        """
        self.upload_dir = Path(upload_dir)
        self.report_dir = Path(report_dir)
        self._ensure_directories()
    
    def _ensure_directories(self) -> None:
        """Create storage directories if they don't exist."""
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.report_dir.mkdir(parents=True, exist_ok=True)
    
    async def save_uploaded_dataset(self, file: UploadFile) -> Tuple[str, pd.DataFrame]:
        """
        Save uploaded CSV file and validate structure.
        
        Args:
            file: Uploaded file object
            
        Returns:
            Tuple of (dataset_id, dataframe)
            
        Raises:
            FileUploadError: If file validation fails
        """
        if not file.filename.endswith('.csv'):
            logger.error(f"Invalid file type: {file.filename}")
            raise FileUploadError("Only CSV files are supported")
        
        dataset_id = str(uuid.uuid4())
        file_path = self.upload_dir / f"{dataset_id}.csv"
        
        try:
            content = await file.read()
            with open(file_path, 'wb') as f:
                f.write(content)
            logger.info(f"File saved: {dataset_id}")
            
            df = pd.read_csv(file_path, keep_default_na=False)
            self._validate_dataset(df)
            logger.info(f"Dataset validated: {dataset_id}, rows={len(df)}")
            return dataset_id, df
        except (DatasetValidationError, FileUploadError):
            file_path.unlink(missing_ok=True)
            raise
        except Exception as e:
            file_path.unlink(missing_ok=True)
            logger.error(f"Dataset upload failed: {e}")
            raise FileUploadError(f"Dataset validation failed: {str(e)}")
    
    def _validate_dataset(self, df: pd.DataFrame) -> None:
        """
        Validate dataset has required columns.
        
        Args:
            df: Dataset dataframe
            
        Raises:
            DatasetValidationError: If required columns are missing
        """
        missing_cols = set(self.REQUIRED_COLUMNS) - set(df.columns)
        if missing_cols:
            raise DatasetValidationError(f"Missing required columns: {', '.join(missing_cols)}")
        
        if df.empty:
            raise DatasetValidationError("Dataset is empty")
    
    def load_dataset(self, dataset_id: str) -> pd.DataFrame:
        """
        Load previously uploaded dataset.
        
        Args:
            dataset_id: Unique dataset identifier
            
        Returns:
            Dataset dataframe
            
        Raises:
            DatasetNotFoundError: If dataset not found
        """
        file_path = self.upload_dir / f"{dataset_id}.csv"
        if not file_path.exists():
            logger.error(f"Dataset not found: {dataset_id}")
            raise DatasetNotFoundError(f"Dataset not found: {dataset_id}")
        
        logger.info(f"Loading dataset: {dataset_id}")
        return pd.read_csv(file_path, keep_default_na=False)
    
    def save_report(self, report_id: str, content: bytes, format: str) -> Path:
        """
        Save generated report to disk.
        
        Args:
            report_id: Unique report identifier
            content: Report file content
            format: File format (docx/pdf)
            
        Returns:
            Path to saved report
        """
        file_path = self.report_dir / f"{report_id}.{format}"
        with open(file_path, 'wb') as f:
            f.write(content)
        return file_path
    
    def get_report_path(self, report_id: str, format: str) -> Path:
        """
        Get path to existing report.
        
        Args:
            report_id: Report identifier
            format: File format
            
        Returns:
            Path to report file
            
        Raises:
            ReportNotFoundError: If report not found
        """
        file_path = self.report_dir / f"{report_id}.{format}"
        if not file_path.exists():
            logger.error(f"Report not found: {report_id}.{format}")
            raise ReportNotFoundError(f"Report not found: {report_id}")
        return file_path
