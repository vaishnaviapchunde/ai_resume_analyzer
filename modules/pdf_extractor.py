"""
modules/pdf_extractor.py — Extract clean text from uploaded PDF resumes.
Uses pdfplumber for layout-aware extraction.
"""
import re
import pdfplumber


def extract_text_from_pdf(filepath: str) -> str:
    """
    Extract all text from a PDF file.

    Args:
        filepath: Absolute path to the PDF file.

    Returns:
        Cleaned string of all text found in the PDF.

    Raises:
        ValueError: If the PDF is empty or unreadable.
    """
    text_parts = []

    try:
        with pdfplumber.open(filepath) as pdf:
            if not pdf.pages:
                raise ValueError("PDF has no pages.")
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
    except Exception as e:
        raise ValueError(f"Failed to extract PDF text: {str(e)}")

    if not text_parts:
        raise ValueError("No readable text found in the PDF. The file may be scanned/image-based.")

    raw_text = "\n".join(text_parts)
    return _clean_text(raw_text)


def _clean_text(text: str) -> str:
    """
    Normalize extracted text:
    - Collapse multiple blank lines
    - Remove non-printable characters
    - Strip excess whitespace
    """
    # Remove non-printable characters (except newline/tab)
    text = re.sub(r"[^\x20-\x7E\n\t]", " ", text)
    # Collapse 3+ newlines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Remove trailing whitespace on each line
    text = "\n".join(line.rstrip() for line in text.splitlines())
    return text.strip()
