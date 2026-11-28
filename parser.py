"""
parser.py - Multi-Format Resume Document Parser
Part of RESUMATE – AI-Powered Resume Parser

This module handles:
1. Validating uploaded files (file format, size limits).
2. Extracting raw text from PDF files using pdfplumber (with pymupdf/fitz fallback).
3. Extracting raw text from DOCX files using python-docx.
4. Cleaning, sanitizing, and normalizing extracted text for downstream NLP processing.
"""

import io
import os
import re
from typing import Tuple, Optional
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
ALLOWED_EXTENSIONS = {".pdf", ".docx"}


class ResumeParserError(Exception):
    """Custom exception raised when resume parsing fails."""
    pass


def validate_file(file_name: str, file_size_bytes: int) -> Tuple[bool, Optional[str]]:
    """
    Validates the uploaded file against allowed extensions and size limits.

    Args:
        file_name (str): Original name of the uploaded file.
        file_size_bytes (int): Size of the file in bytes.

    Returns:
        (bool, Optional[str]): Tuple of (is_valid, error_message).
    """
    _, ext = os.path.splitext(file_name.lower())

    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported file format '{ext}'. Only PDF (.pdf) and Word (.docx) documents are supported."

    max_bytes = MAX_FILE_SIZE_MB * 1024 * 1024
    if file_size_bytes > max_bytes:
        return False, f"File size ({file_size_bytes / (1024*1024):.2f} MB) exceeds maximum allowed limit of {MAX_FILE_SIZE_MB} MB."

    if file_size_bytes == 0:
        return False, "Uploaded file is empty (0 bytes)."

    return True, None


def sanitize_text(text: str) -> str:
    """
    Cleans and standardizes extracted text by removing control characters,
    normalizing whitespace, and standardizing bullet points and line breaks.

    Args:
        text (str): Raw extracted document text.

    Returns:
        str: Cleaned, structured text.
    """
    if not text:
        return ""

    # Replace null bytes and non-printable control characters (except newline, tab, cr)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", " ", text)

    # Standardize bullet symbols to simple hyphens
    text = re.sub(r"[\u2022\u2023\u25E6\u2043\u2219\u25AA\u25CF\u25BA\u2714\u2713]", "\n- ", text)

    # Standardize curly quotes and apostrophes
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2018", "'").replace("\u2019", "'")

    # Replace excessive horizontal spaces/tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Collapse more than two consecutive newlines into two
    text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)

    return text.strip()


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extracts text from PDF bytes using pdfplumber, falling back to pymupdf (fitz).

    Args:
        file_bytes (bytes): Binary content of the PDF file.

    Returns:
        str: Extracted text.

    Raises:
        ResumeParserError: If PDF cannot be read or is encrypted/corrupt.
    """
    extracted_text = []

    # Primary strategy: pdfplumber for accurate layout and text flow
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            if len(pdf.pages) == 0:
                raise ResumeParserError("The PDF document contains no pages.")
            for page_num, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text()
                if page_text:
                    extracted_text.append(page_text)
        if extracted_text:
            return sanitize_text("\n\n".join(extracted_text))
    except Exception as e_plumber:
        # If pdfplumber encounters an error, attempt pymupdf fallback
        pass

    # Secondary strategy: PyMuPDF (fitz)
    try:
        import fitz  # pymupdf
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        if doc.is_encrypted:
            raise ResumeParserError("The PDF document is password-protected and cannot be parsed.")
        for page in doc:
            page_text = page.get_text()
            if page_text:
                extracted_text.append(page_text)
        doc.close()
    except Exception as e_mupdf:
        raise ResumeParserError(f"Failed to extract text from PDF: {str(e_mupdf)}")

    combined = "\n\n".join(extracted_text)
    if not combined.strip():
        raise ResumeParserError("The PDF appears to be a scanned image or empty. No selectable text was found.")

    return sanitize_text(combined)


def extract_text_from_docx(file_bytes: bytes) -> str:
    """
    Extracts text from DOCX bytes using python-docx.
    Processes paragraphs as well as tables for comprehensive text recovery.

    Args:
        file_bytes (bytes): Binary content of the DOCX file.

    Returns:
        str: Extracted text.

    Raises:
        ResumeParserError: If DOCX cannot be opened or parsed.
    """
    try:
        from docx import Document
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = []

        # Extract text from standard document paragraphs
        for p in doc.paragraphs:
            if p.text.strip():
                paragraphs.append(p.text.strip())

        # Extract text from tables (resumes often put contact info or skills in tables)
        for table in doc.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_cells:
                    # Deduplicate adjacent cells if merged
                    deduped = []
                    for c in row_cells:
                        if not deduped or deduped[-1] != c:
                            deduped.append(c)
                    paragraphs.append(" | ".join(deduped))

        combined = "\n".join(paragraphs)
        if not combined.strip():
            raise ResumeParserError("The Word (.docx) document contains no extractable text.")

        return sanitize_text(combined)
    except Exception as e:
        raise ResumeParserError(f"Failed to read DOCX file: {str(e)}")


def parse_resume(file_bytes: bytes, file_name: str) -> str:
    """
    High-level entry point to parse a resume from either PDF or DOCX format.

    Args:
        file_bytes (bytes): Binary content of the uploaded resume.
        file_name (str): Original filename with extension.

    Returns:
        str: Cleaned, extracted text.

    Raises:
        ResumeParserError: On validation or parsing failure.
    """
    is_valid, error_msg = validate_file(file_name, len(file_bytes))
    if not is_valid:
        raise ResumeParserError(error_msg)

    _, ext = os.path.splitext(file_name.lower())

    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext == ".docx":
        return extract_text_from_docx(file_bytes)
    else:
        raise ResumeParserError(f"Unsupported extension '{ext}'")
