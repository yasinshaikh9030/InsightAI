import io
import logging
import cloudinary
import cloudinary.api
import cloudinary.uploader
from typing import Dict, Any, List
from backend.rag.loader import extract_pages_from_bytes
from backend.rag.splitter import split_document_pages
from backend.services.evaluation_data import save_raw_upload
from backend.rag.vectordb import add_documents_to_db, delete_documents_by_cloudinary_url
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
                all_resources.extend({**resource, "_resource_type": rtype} for resource in result.get("resources", []))
            except Exception:
                pass  # resource type may have no results

        pdfs = []
        seen = set()
        for r in all_resources:
            public_id = r.get("public_id", "")
            identity = (r.get("_resource_type"), public_id)
            if identity in seen:
                continue
            seen.add(identity)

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
                "resource_type": r.get("_resource_type"),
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
    4. Embed chunks into Qdrant Cloud
    5. Return result with Cloudinary view + download URLs
    """
    save_raw_upload(file_bytes, filename, "pdf")
    pages = extract_pages_from_bytes(file_bytes)
    docs = split_document_pages(pages)
    if not docs:
        raise ValueError("No extractable text was found in this PDF. Scanned documents require OCR.")
    text = "\n\n".join(page["text"] for page in pages if page["text"].strip())
    cloudinary_res = {}

    # A Cloudinary URL uniquely links the visible document to its Qdrant chunks.
    if not is_cloudinary_configured():
        raise RuntimeError("Cloudinary must be configured to upload and manage PDF documents.")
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
            raise RuntimeError("PDF upload to Cloudinary failed; no vectors were indexed.") from e
    if not cloudinary_res.get("secure_url"):
        raise RuntimeError("Cloudinary did not return a URL; no vectors were indexed.")

    # 2. Extract text from PDF bytes (in-memory)
    # Text extraction and page-aware splitting completed before remote uploads.

    # Attach source metadata
    for doc in docs:
        doc.metadata["source"] = filename
        if cloudinary_res.get("secure_url"):
            doc.metadata["cloudinary_url"] = cloudinary_res.get("secure_url")

    # 4. Embed into Qdrant Cloud
    add_documents_to_db(docs)

    stats = {
        "char_count": len(text),
        "word_count": len(text.split()),
        "chunk_count": len(docs),
        "page_count": len(pages),
        "empty_page_count": sum(not page["text"].strip() for page in pages),
    }

    return {
        "filename": filename,
        "stats": stats,
        "url": cloudinary_res.get("secure_url"),
        "view_url": cloudinary_res.get("view_url"),
        "download_url": cloudinary_res.get("download_url"),
        "message": f"Successfully ingested '{filename}' and stored in vector database"
    }


def delete_pdf(filename: str, pdf: dict) -> dict:
    """
    Deletes a PDF:
    1. Removes chunks from Qdrant by source metadata
    2. Deletes from Cloudinary (image resource type)
    """
    url = pdf.get("url")
    public_id = pdf.get("cloudinary_public_id")
    resource_type = pdf.get("resource_type")
    if not url or not public_id or resource_type not in ("image", "raw"):
        raise ValueError("Cannot safely identify this PDF in both storage systems.")
    # Chunks are tagged with the exact URL returned during this upload. Matching
    # filenames alone is unsafe when two files share a prefix or a name.
    delete_documents_by_cloudinary_url(url)
    _init_cloudinary()
    result = cloudinary.uploader.destroy(public_id, resource_type=resource_type)
    if result.get("result") not in ("ok", "not found"):
        raise RuntimeError("Qdrant chunks were removed, but Cloudinary deletion failed. Retry deletion.")

    return {
        "filename": filename,
        "deleted": True,
        "errors": [],
        "message": f"'{filename}' removed from vector DB and Cloudinary."
    }
