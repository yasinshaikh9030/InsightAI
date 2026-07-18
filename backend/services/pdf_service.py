import json
from pathlib import Path
from backend.config import UPLOAD_DIR, DATABASE_DIR
from backend.rag.loader import extract_text
from backend.rag.splitter import split_document_text
from backend.rag.vectordb import add_documents_to_db

PDF_METADATA_FILE = DATABASE_DIR / "pdfs.json"

def _ensure_pdf_metadata():
    if not PDF_METADATA_FILE.exists():
        with open(PDF_METADATA_FILE, "w") as f:
            json.dump([], f)

def get_processed_pdfs() -> list:
    _ensure_pdf_metadata()
    try:
        with open(PDF_METADATA_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []

def _add_pdf_to_metadata(filename: str, file_path: str, stats: dict):
    pdfs = get_processed_pdfs()
    # Check if exists, update or add
    exists = False
    for pdf in pdfs:
        if pdf["filename"] == filename:
            pdf["stats"] = stats
            exists = True
            break
    if not exists:
        pdfs.append({
            "filename": filename,
            "path": file_path,
            "stats": stats
        })
    with open(PDF_METADATA_FILE, "w") as f:
        json.dump(pdfs, f, indent=2)

def process_pdf_upload(file_path: Path, filename: str) -> dict:
    """
    Extracts text, splits it, stores embeddings in ChromaDB, and logs it in metadata.
    """
    # 1. Extract text
    text = extract_text(str(file_path))
    
    # 2. Split text
    docs = split_document_text(text)
    if not docs:
        raise ValueError("No text chunks could be generated from the document.")
    
    # 3. Add to ChromaDB
    add_documents_to_db(docs)
    
    # Calculate stats
    stats = {
        "char_count": len(text),
        "word_count": len(text.split()),
        "chunk_count": len(docs)
    }
    
    # 4. Save metadata
    _add_pdf_to_metadata(filename, str(file_path), stats)
    
    return {
        "filename": filename,
        "stats": stats,
        "message": f"Successfully ingested {filename}"
    }
