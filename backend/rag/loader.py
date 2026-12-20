import io
import fitz  # PyMuPDF
from pathlib import Path


def extract_text(pdf_path: str) -> str:
    """
    Extracts all text from a PDF file path using PyMuPDF.
    Fallback placeholder added for scanned/empty pages.
    """
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found at {pdf_path}")

    doc = fitz.open(str(path))
    return _extract_from_doc(doc, path.name)


def extract_text_from_bytes(file_bytes: bytes, filename: str) -> str:
    """
    Extracts all text from PDF bytes in memory (no disk write required).
    Used for cloud-native upload processing.
    """
    doc = fitz.open(stream=io.BytesIO(file_bytes), filetype="pdf")
    return _extract_from_doc(doc, filename)


def extract_pages_from_bytes(file_bytes: bytes) -> list[dict]:
    """Return real text per page, preserving zero- and one-based page numbers."""
    with fitz.open(stream=io.BytesIO(file_bytes), filetype="pdf") as doc:
        return [{"page_index": index, "page_number": index + 1, "text": page.get_text()} for index, page in enumerate(doc)]


def _extract_from_doc(doc: fitz.Document, filename: str) -> str:
    """
    Core text extraction from an open fitz.Document.
    Adds placeholder text for scanned/empty pages so chunking doesn't fail.
    """
    text_content = []
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        page_text = page.get_text()
        if not page_text.strip():
            page_text = f"[Scanned page image or empty content on Page {page_num + 1} of document {filename}]"
        text_content.append(page_text)
    doc.close()
    return "\n\n".join(text_content)
