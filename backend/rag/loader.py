import fitz # PyMuPDF
from pathlib import Path

def extract_text(pdf_path: str) -> str:
    """
    Extracts all text from a PDF file using PyMuPDF (fitz).
    If a page has no text content (e.g. image-only/scanned), we add a metadata placeholder
    so that chunking and indexing doesn't fail.
    """
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found at {pdf_path}")
        
    doc = fitz.open(str(path))
    text_content = []
    
    filename = path.name
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        page_text = page.get_text()
        if not page_text.strip():
            page_text = f"[Scanned page image or empty content on Page {page_num + 1} of document {filename}]"
        text_content.append(page_text)
        
    doc.close()
    return "\n\n".join(text_content)
