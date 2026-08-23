import io
import logging
import cloudinary
import cloudinary.api
import cloudinary.uploader
from typing import Dict, Any, List
from backend.rag.loader import extract_text_from_bytes
from backend.rag.splitter import split_document_text
from backend.rag.vectordb import add_documents_to_db, get_vector_db
from backend.services.cloudinary_service import is_cloudinary_configured, _init_cloudinary

logger = logging.getLogger(__name__)

CLOUDINARY_FOLDER = "insight_ai/pdfs"


def _make_download_url(secure_url: str) -> str:
    """
    Injects fl_attachment into any Cloudinary URL to force browser download.
    Handles both image/upload and raw/upload URL formats.
    """
    if not secure_url:
        return secure_url
    if "/image/upload/" in secure_url:
        return secure_url.replace("/image/upload/", "/image/upload/fl_attachment/", 1)
    if "/raw/upload/" in secure_url:
        return secure_url.replace("/raw/upload/", "/raw/upload/fl_attachment/", 1)
    return secure_url


def _cloudinary_list_pdfs() -> List[Dict[str, Any]]:
    """
    Fetches the list of uploaded PDFs from Cloudinary.
    Queries both 'image' and 'raw' resource types so files uploaded
    before the image-type migration are still visible.
    """
    if not is_cloudinary_configured():
        return []
    try:
        _init_cloudinary()
        all_resources = []
        for rtype in ("image", "raw"):
            try:
                result = cloudinary.api.resources(
                    type="upload",
                    resource_type=rtype,
                    prefix=CLOUDINARY_FOLDER,
                    max_results=100
                )
                all_resources.extend(result.get("resources", []))
            except Exception:
                pass  # resource type may have no results

        pdfs = []
        seen = set()
        for r in all_resources:
            public_id = r.get("public_id", "")
            if public_id in seen:
                continue
            seen.add(public_id)

            secure_url = r.get("secure_url", "")
            # Extract filename from the URL (last path segment)
            url_parts = secure_url.rstrip("/").split("/")
            filename = url_parts[-1] if url_parts else public_id.split("/")[-1]
            if not filename.lower().endswith(".pdf"):
                filename += ".pdf"

            download_url = _make_download_url(secure_url)

            pdfs.append({
                "filename": filename,
                "url": secure_url,
                "view_url": secure_url,
                "download_url": download_url,
                "cloudinary_public_id": public_id,
                "bytes": r.get("bytes", 0),
                "created_at": r.get("created_at", ""),
                "stats": {}
            })
        return pdfs
    except Exception as e:
        logger.error(f"Failed to list PDFs from Cloudinary: {e}")
        return []


def get_processed_pdfs() -> List[Dict[str, Any]]:
    """
    Returns list of uploaded PDFs from Cloudinary (cloud-first, no local disk).
    """
    return _cloudinary_list_pdfs()


def process_pdf_upload(file_bytes: bytes, filename: str) -> dict:
    """
    Fully in-memory PDF processing pipeline:
    1. Upload raw bytes to Cloudinary as resource_type='image' (inline-viewable)
    2. Extract text from bytes
    3. Split into chunks
    4. Embed chunks into ChromaDB
    5. Return result with Cloudinary view + download URLs
    """
    cloudinary_res = {}

    # 1. Upload PDF bytes to Cloudinary as 'image' type (serves PDFs inline in browsers)
    if is_cloudinary_configured():
        try:
            _init_cloudinary()
            # Wrap bytes in BytesIO so Cloudinary SDK handles it correctly
            file_obj = io.BytesIO(file_bytes)
            response = cloudinary.uploader.upload(
                file_obj,
                folder=CLOUDINARY_FOLDER,
                resource_type="image",      # 'image' type = inline PDF viewing
                use_filename=True,
                unique_filename=True,
                public_id=filename.rsplit(".", 1)[0]  # strip .pdf for public_id
            )
            secure_url = response.get("secure_url", "")
            cloudinary_res = {
                "url": secure_url,
                "secure_url": secure_url,
                "view_url": secure_url,
                "download_url": _make_download_url(secure_url),
                "public_id": response.get("public_id"),
                "bytes": response.get("bytes"),
                "status": "success"
            }
            logger.info(f"Uploaded '{filename}' to Cloudinary (image type): {secure_url}")
        except Exception as e:
            logger.error(f"Cloudinary upload failed for '{filename}': {e}")
            cloudinary_res = {"error": str(e)}

    # 2. Extract text from PDF bytes (in-memory)
    text = extract_text_from_bytes(file_bytes, filename)

    # 3. Split text into chunks
    docs = split_document_text(text)
    if not docs:
        raise ValueError("No text chunks could be generated from the document.")

    # Attach source metadata
    for doc in docs:
        doc.metadata["source"] = filename
        if cloudinary_res.get("secure_url"):
            doc.metadata["cloudinary_url"] = cloudinary_res.get("secure_url")

    # 4. Embed into ChromaDB
    add_documents_to_db(docs)

    stats = {
        "char_count": len(text),
        "word_count": len(text.split()),
        "chunk_count": len(docs)
    }

    return {
        "filename": filename,
        "stats": stats,
        "url": cloudinary_res.get("secure_url"),
        "view_url": cloudinary_res.get("view_url"),
        "download_url": cloudinary_res.get("download_url"),
        "message": f"Successfully ingested '{filename}' and stored in vector database"
    }


def delete_pdf(filename: str) -> dict:
    """
    Deletes a PDF:
    1. Removes chunks from ChromaDB by source metadata
    2. Deletes from Cloudinary (image resource type)
    """
    errors = []

    # 1. Remove chunks from Chroma
    try:
        db = get_vector_db()
        collection = db._collection
        results = collection.get(where={"source": filename})
        ids_to_delete = results.get("ids", [])
        if ids_to_delete:
            collection.delete(ids=ids_to_delete)
            logger.info(f"Deleted {len(ids_to_delete)} Chroma chunks for '{filename}'")
        else:
            logger.warning(f"No Chroma chunks found for source='{filename}'")
    except Exception as e:
        logger.error(f"Chroma deletion failed for '{filename}': {e}")
        errors.append(f"Chroma: {str(e)}")

    # 2. Remove from Cloudinary (image resource type)
    try:
        if is_cloudinary_configured():
            _init_cloudinary()
            result = cloudinary.api.resources(
                type="upload",
                resource_type="image",
                prefix=CLOUDINARY_FOLDER,
                max_results=100
            )
            # Match by filename in the URL
            base_name = filename.rsplit(".", 1)[0].lower()
            matched = [
                r for r in result.get("resources", [])
                if r.get("public_id", "").split("/")[-1].lower().startswith(base_name)
            ]
            for r in matched:
                public_id = r.get("public_id")
                del_result = cloudinary.uploader.destroy(public_id, resource_type="image")
                logger.info(f"Cloudinary deleted '{public_id}': {del_result}")
    except Exception as e:
        logger.error(f"Cloudinary deletion failed for '{filename}': {e}")
        errors.append(f"Cloudinary: {str(e)}")

    return {
        "filename": filename,
        "deleted": True,
        "errors": errors,
        "message": f"'{filename}' removed from vector DB and Cloudinary."
    }
