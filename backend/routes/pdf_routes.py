from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.services.pdf_service import process_pdf_upload, get_processed_pdfs, delete_pdf

router = APIRouter(prefix="/api/pdf", tags=["PDF RAG"])


@router.post("/upload")
async def upload_pdf_file(file: UploadFile = File(...)):
    """
    Accepts a PDF upload, processes it fully in-memory:
    - No local disk write
    - Uploads original bytes directly to Cloudinary
    - Embeds text chunks into Qdrant
    """
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    try:
        # Read file bytes into memory — no disk write at all
        file_bytes = await file.read()
        result = process_pdf_upload(file_bytes, file.filename)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {str(e)}")


@router.get("/list")
async def list_processed_pdfs():
    """
    Returns list of uploaded PDFs fetched directly from Cloudinary.
    No local JSON file — cloud is the source of truth.
    """
    try:
        return get_processed_pdfs()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{filename}")
async def delete_pdf_file(filename: str):
    """
    Deletes a PDF: removes chunks from Qdrant and deletes from Cloudinary.
    No local file to remove.
    """
    try:
        # Check it exists in Cloudinary first
        pdfs = get_processed_pdfs()
        matches = [p for p in pdfs if p["filename"] == filename]
        if not matches:
            raise HTTPException(status_code=404, detail=f"PDF '{filename}' not found in Cloudinary index.")
        if len(matches) != 1:
            raise HTTPException(status_code=409, detail="Multiple PDFs have the same displayed filename; deletion requires an unambiguous match.")
        result = delete_pdf(filename, matches[0])
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete PDF: {str(e)}")
