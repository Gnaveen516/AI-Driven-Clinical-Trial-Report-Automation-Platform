"""
Report generation service for creating formatted clinical trial reports.
Supports DOCX and PDF output formats.
"""

import logging
from typing import Dict, Any
from io import BytesIO
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from datetime import datetime

logger = logging.getLogger(__name__)


class ReportService:
    """Service for generating formatted clinical trial reports."""
    
    def generate_docx_report(
        self,
        sections: Dict[str, str],
        analysis: Dict[str, Any],
        study_title: str = "Clinical Trial Summary Report",
        sponsor_name: str = "Not Specified"
    ) -> bytes:
        """
        Generate DOCX formatted clinical report.
        
        Args:
            sections: Report sections from LLM
            analysis: Statistical analysis data
            study_title: Study title
            sponsor_name: Sponsor organization
            
        Returns:
            DOCX file as bytes
        """
        logger.info("Generating DOCX report")
        
        doc = Document()
        
        # Title
        title = doc.add_heading(study_title, level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Metadata
        doc.add_paragraph(f"Sponsor: {sponsor_name}")
        doc.add_paragraph(f"Report Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
        doc.add_paragraph()
        
        # Study Overview
        doc.add_heading("1. Study Overview", level=1)
        doc.add_paragraph(sections.get("study_overview", ""))
        doc.add_paragraph()
        
        # Population Summary
        doc.add_heading("2. Population Summary", level=1)
        doc.add_paragraph(sections.get("population_summary", ""))
        self._add_treatment_table(doc, analysis['treatment_groups'])
        doc.add_paragraph()
        
        # Safety Analysis
        doc.add_heading("3. Safety Analysis", level=1)
        doc.add_paragraph(sections.get("safety_analysis", ""))
        self._add_adverse_events_table(doc, analysis['adverse_events'])
        doc.add_paragraph()
        
        # Key Observations
        doc.add_heading("4. Key Observations", level=1)
        doc.add_paragraph(sections.get("key_observations", ""))
        doc.add_paragraph()
        
        # Data Quality
        doc.add_heading("5. Data Quality Summary", level=1)
        if analysis['missing_data']:
            doc.add_paragraph("Missing Data Summary:")
            for col, count in analysis['missing_data'].items():
                doc.add_paragraph(f"  • {col}: {count} missing values", style='List Bullet')
        else:
            doc.add_paragraph("No missing data detected.")
        
        # Save to bytes
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        
        logger.info("DOCX report generated successfully")
        return buffer.getvalue()
    
    def _add_treatment_table(self, doc: Document, treatment_groups: Dict[str, int]) -> None:
        """Add treatment groups table to document."""
        table = doc.add_table(rows=len(treatment_groups) + 1, cols=2)
        table.style = 'Light Grid Accent 1'
        
        # Header
        header_cells = table.rows[0].cells
        header_cells[0].text = "Treatment Group"
        header_cells[1].text = "Patient Count"
        
        # Data
        for idx, (group, count) in enumerate(treatment_groups.items(), start=1):
            row_cells = table.rows[idx].cells
            row_cells[0].text = str(group)
            row_cells[1].text = str(count)
    
    def _add_adverse_events_table(self, doc: Document, adverse_events: Dict[str, int]) -> None:
        """Add adverse events table to document."""
        if not adverse_events:
            doc.add_paragraph("No adverse events reported.")
            return
        
        # Limit to top 10
        top_events = dict(list(adverse_events.items())[:10])
        
        table = doc.add_table(rows=len(top_events) + 1, cols=2)
        table.style = 'Light Grid Accent 1'
        
        # Header
        header_cells = table.rows[0].cells
        header_cells[0].text = "Adverse Event"
        header_cells[1].text = "Frequency"
        
        # Data
        for idx, (event, count) in enumerate(top_events.items(), start=1):
            row_cells = table.rows[idx].cells
            row_cells[0].text = str(event)
            row_cells[1].text = str(count)
    
    def generate_pdf_report(
        self,
        sections: Dict[str, str],
        analysis: Dict[str, Any],
        study_title: str = "Clinical Trial Summary Report",
        sponsor_name: str = "Not Specified"
    ) -> bytes:
        """
        Generate PDF formatted clinical report.
        
        Args:
            sections: Report sections from LLM
            analysis: Statistical analysis data
            study_title: Study title
            sponsor_name: Sponsor organization
            
        Returns:
            PDF file as bytes
        """
        logger.info("Generating PDF report")
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
            alignment=1  # Center
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Title
        story.append(Paragraph(study_title, title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Metadata
        story.append(Paragraph(f"<b>Sponsor:</b> {sponsor_name}", styles['Normal']))
        story.append(Paragraph(f"<b>Report Generated:</b> {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Sections
        story.append(Paragraph("1. Study Overview", heading_style))
        story.append(Paragraph(sections.get("study_overview", ""), styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("2. Population Summary", heading_style))
        story.append(Paragraph(sections.get("population_summary", ""), styles['Normal']))
        story.append(Spacer(1, 0.1*inch))
        self._add_pdf_treatment_table(story, analysis['treatment_groups'])
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("3. Safety Analysis", heading_style))
        story.append(Paragraph(sections.get("safety_analysis", ""), styles['Normal']))
        story.append(Spacer(1, 0.1*inch))
        self._add_pdf_adverse_events_table(story, analysis['adverse_events'])
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("4. Key Observations", heading_style))
        story.append(Paragraph(sections.get("key_observations", ""), styles['Normal']))
        
        doc.build(story)
        buffer.seek(0)
        
        logger.info("PDF report generated successfully")
        return buffer.getvalue()
    
    def _add_pdf_treatment_table(self, story: list, treatment_groups: Dict[str, int]) -> None:
        """Add treatment groups table to PDF."""
        data = [["Treatment Group", "Patient Count"]]
        data.extend([[str(k), str(v)] for k, v in treatment_groups.items()])
        
        table = Table(data, colWidths=[3*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
    
    def _add_pdf_adverse_events_table(self, story: list, adverse_events: Dict[str, int]) -> None:
        """Add adverse events table to PDF."""
        if not adverse_events:
            story.append(Paragraph("No adverse events reported.", getSampleStyleSheet()['Normal']))
            return
        
        top_events = dict(list(adverse_events.items())[:10])
        data = [["Adverse Event", "Frequency"]]
        data.extend([[str(k), str(v)] for k, v in top_events.items()])
        
        table = Table(data, colWidths=[3*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
