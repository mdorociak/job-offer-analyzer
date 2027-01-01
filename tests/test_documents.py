from io import BytesIO
from pathlib import Path

import pytest
from pypdf import PdfWriter

from app.extraction.documents import DocumentError, read_pdf
from app.extraction.evidence import is_quoted

SAMPLES = Path(__file__).parent.parent / "data" / "samples"

def pdf_without_text() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    buffer = BytesIO()
    writer.write(buffer)
    return buffer.getvalue()

def test_text_is_read_from_a_pdf():
    text = read_pdf((SAMPLES / "junior-ai-engineer.pdf").read_bytes())

    assert is_quoted("bardzo dobra znajomość Pythona i SQL", text)

def test_scan_says_ocr_is_needed():
    with pytest.raises(DocumentError, match="OCR needed"):
        read_pdf(pdf_without_text())

def test_file_that_is_not_a_pdf_is_rejected():
    with pytest.raises(DocumentError, match="can't be read"):
        read_pdf(b"not a pdf")