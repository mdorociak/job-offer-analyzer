from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PyPdfError

class DocumentError(Exception):
    "The offer can't be read from this input"

def read_pdf(content: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(content))
        text = "\n".join(page.extract_text() for page in reader.pages)
    except PyPdfError as error:
        raise DocumentError(f"This file can't be read as a PDF: {error}") from error

    if not text.strip():
        raise DocumentError(
            "OCR needed: this PDF has no text, only images. Paste the offer text instead."
        )
    return text
