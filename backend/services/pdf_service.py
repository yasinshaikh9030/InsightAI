import json
import logging
import cloudinary
import cloudinary.uploader
from pathlib import Path
from typing import Dict, Any, List
from backend.config import UPLOAD_DIR, DATABASE_DIR
from backend.rag.loader import extract_text
from backend.rag.splitter import split_document_text
from backend.rag.vectordb import add_documents_to_db, get_vector_db
from backend.services.cloudinary_service import upload_file_to_cloudinary, is_cloudinary_configured

logger = logging.getLogger(__name__)
PDF_METADATA_FILE = DATABASE_DIR / "pdfs.json"


def _ensure_pdf_metadata():
    if not PDF_METADATA_FILE.exists():
        with open(PDF_METADATA_FILE, "w") as f:
            json.dump([], f)


def get_processed_pdfs() -> List[Dict[str, Any]]:
    _ensure_pdf_metadata()
    try:
        with open(PDF_METADATA_FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading PDF metadata: {e}")
        return []


def _add_pdf_to_metadata(filename: str, file_path: str, stats: dict, cloudinary_data: dict = None):
    pdfs = get_processed_pdfs()
    exists = False
    for pdf in pdfs:
        if pdf["filename"] == filename:
            pdf["stats"] = stats
            if cloudinary_data and cloudinary_data.get("secure_url"):
                pdf["url"] = cloudinary_data.get("secure_url")
                pdf["cloudinary_public_id"] = cloudinary_data.get("public_id")
            exists = True
            break
    if not exists:
        pdf_entry = {
            "filename": filename,
            "path": file_path,
            "stats": stats,
            "url": cloudinary_data.get("secure_url") if cloudinary_data else None,
            "cloudinary_public_id": cloudinary_data.get("public_id") if cloudinary_data else None
        }
        pdfs.append(pdf_entry)

    with open(PDF_METADATA_FILE, "w") as f:
        json.dump(pdfs, f, indent=2)


def process_pdf_upload(file_path: Path, filename: str) -> dict:
    """
    Extracts text, splits it, stores embeddings in ChromaDB (Cloud/Local),
    uploads original PDF to Cloudinary, and logs metadata.
    """
    # 1. Upload original file to Cloudinary
    cloudinary_res = {}
    if is_cloudinary_configured():
        try:
            cloudinary_res = upload_file_to_cloudinary(
                file_path=file_path,
                folder="insight_ai/pdfs",
                resource_type="raw"
            )
            logger.info(f"Uploaded {filename} to Cloudinary: {cloudinary_res.get('secure_url')}")
        except Exception as e:
            logger.error(f"Cloudinary upload failed for {filename}: {e}")
            cloudinary_res = {"error": str(e)}

    # 2. Extract text from PDF
    text = extract_text(str(file_path))

    # 3. Split text into chunks
    docs = split_document_text(text)
    if not docs:
        raise ValueError("No text chunks could be generated from the document.")

    # Attach source metadata to docs
    for doc in docs:
        doc.metadata["source"] = filename
        if cloudinary_res.get("secure_url"):
            doc.metadata["cloudinary_url"] = cloudinary_res.get("secure_url")

    # 4. Add to Chroma Vector DB
    add_documents_to_db(docs)

    # Calculate stats
    stats = {
        "char_count": len(text),
        "word_count": len(text.split()),
        "chunk_count": len(docs)
    }

    # 5. Save metadata
    _add_pdf_to_metadata(filename, str(file_path), stats, cloudinary_res)

    return {
        "filename": filename,
        "stats": stats,
        "url": cloudinary_res.get("secure_url"),
        "message": f"Successfully ingested {filename} and stored in vector database"
    }


def delete_pdf(filename: str) -> dict:
    """
    Deletes a PDF by filename:
    1. Removes its chunks from Chroma vector DB (cloud or local) by source metadata
    2. Deletes original file from Cloudinary
    3. Deletes local copy from uploads/
    4. Removes entry from pdfs.json metadata
    """
    errors = []

    # 1. Remove chunks from Chroma (filter by source == filename)
    try:
        db = get_vector_db()
        collection = db._collection
        results = collection.get(where={"source": filename})
        ids_to_delete = results.get("ids", [])
        if ids_to_delete:
            collection.delete(ids=ids_to_delete)
            logger.info(f"Deleted {len(ids_to_delete)} chunks for '{filename}' from Chroma")
        else:
            logger.warning(f"No Chroma chunks found for source='{filename}'")
    except Exception as e:
        logger.error(f"Chroma deletion failed for '{filename}': {e}")
        errors.append(f"Chroma: {str(e)}")

    # 2. Remove from Cloudinary
    pdfs = get_processed_pdfs()
    pdf_entry = next((p for p in pdfs if p["filename"] == filename), None)
    if pdf_entry and pdf_entry.get("cloudinary_public_id") and is_cloudinary_configured():
        try:
            result = cloudinary.uploader.destroy(
                pdf_entry["cloudinary_public_id"],
                resource_type="raw"
            )
            logger.info(f"Cloudinary delete result for '{filename}': {result}")
        except Exception as e:
            logger.error(f"Cloudinary deletion failed for '{filename}': {e}")
            errors.append(f"Cloudinary: {str(e)}")

    # 3. Delete local file from uploads/
    local_path = UPLOAD_DIR / filename
    if local_path.exists():
        try:
            local_path.unlink()
            logger.info(f"Deleted local file: {local_path}")
        except Exception as e:
            logger.error(f"Local file deletion failed: {e}")
            errors.append(f"Local file: {str(e)}")

    # 4. Remove from metadata JSON
    updated_pdfs = [p for p in pdfs if p["filename"] != filename]
    with open(PDF_METADATA_FILE, "w") as f:
        json.dump(updated_pdfs, f, indent=2)

    return {
        "filename": filename,
        "deleted": True,
        "errors": errors,
        "message": f"'{filename}' removed from vector DB, Cloudinary, and metadata."
    }
