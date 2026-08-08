"""
File handling utilities for different document formats
"""

import os
import csv
import tempfile
from typing import Any, List, Dict
from pathlib import Path

# Import document processing libraries
from unstructured.partition.auto import partition
from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation

class DocumentProcessor:
    """Handle extraction of text from various document formats"""
    
    SUPPORTED_FORMATS = {
        'pdf': 'application/pdf',
        'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'csv': 'text/csv',
        'txt': 'text/plain',
    }
    
    @staticmethod
    def process_file(file_path: str) -> str:
        """
        Extract text from a document file
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Extracted text as string
        """
        file_ext = Path(file_path).suffix.lower().lstrip('.')
        
        # Use unstructured for most formats
        if file_ext in ['pdf', 'docx', 'pptx', 'xlsx']:
            return DocumentProcessor._extract_with_unstructured(file_path)
        elif file_ext == 'csv':
            return DocumentProcessor._extract_csv(file_path)
        elif file_ext == 'txt':
            return DocumentProcessor._extract_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
    
    @staticmethod
    def _extract_with_unstructured(file_path: str) -> str:
        """Extract text using unstructured library"""
        try:
            elements = partition(filename=file_path)
            text = "\n".join([str(el) for el in elements])
            return text
        except Exception as e:
            print(f"Error using unstructured: {e}")
            # Fallback to specific parsers
            return DocumentProcessor._fallback_extract(file_path)
    
    @staticmethod
    def _fallback_extract(file_path: str) -> str:
        """Fallback extraction methods for specific formats"""
        file_ext = Path(file_path).suffix.lower().lstrip('.')
        
        if file_ext == 'pdf':
            return DocumentProcessor._extract_pdf(file_path)
        elif file_ext == 'docx':
            return DocumentProcessor._extract_docx(file_path)
        elif file_ext == 'pptx':
            return DocumentProcessor._extract_pptx(file_path)
        elif file_ext == 'xlsx':
            return DocumentProcessor._extract_xlsx(file_path)
        else:
            return ""
    
    @staticmethod
    def _extract_pdf(file_path: str) -> str:
        """Extract text from PDF using pypdf"""
        text = []
        try:
            reader = PdfReader(file_path)
            for page in reader.pages:
                text.append(page.extract_text())
        except Exception as e:
            print(f"Error extracting PDF: {e}")
        return "\n".join(text)
    
    @staticmethod
    def _extract_docx(file_path: str) -> str:
        """Extract text from DOCX using python-docx"""
        text = []
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text.append(paragraph.text)
        except Exception as e:
            print(f"Error extracting DOCX: {e}")
        return "\n".join(text)
    
    @staticmethod
    def _extract_pptx(file_path: str) -> str:
        """Extract text from PPTX using python-pptx"""
        text = []
        try:
            prs = Presentation(file_path)
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        if shape.text.strip():
                            text.append(shape.text)
        except Exception as e:
            print(f"Error extracting PPTX: {e}")
        return "\n".join(text)
    
    @staticmethod
    def _extract_xlsx(file_path: str) -> str:
        """Extract text from XLSX using openpyxl"""
        text = []
        try:
            wb = load_workbook(file_path, data_only=True)
            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values=True):
                    row_text = " ".join([str(cell) for cell in row if cell is not None])
                    if row_text.strip():
                        text.append(row_text)
        except Exception as e:
            print(f"Error extracting XLSX: {e}")
        return "\n".join(text)
    
    @staticmethod
    def _extract_csv(file_path: str) -> str:
        """Extract text from CSV"""
        text = []
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                for row in reader:
                    row_text = " ".join(row)
                    if row_text.strip():
                        text.append(row_text)
        except Exception as e:
            print(f"Error extracting CSV: {e}")
        return "\n".join(text)
    
    @staticmethod
    def _extract_txt(file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()