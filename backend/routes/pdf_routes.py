from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.services.pdf_service import process_pdf_upload, get_processed_pdfs, delete_pdf
from backend.config import UPLOAD_DIR
import shutil
from pathlib import Path

router = APIRouter(prefix="/api/pdf", tags=["PDF RAG"])


@router.post("/upload")
async def upload_pdf_file(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    temp_path = UPLOAD_DIR / file.filename
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = process_pdf_upload(temp_path, file.filename)
        return result
    except Exception as e:
        if temp_path.exists():
            temp_path.unlink()
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {str(e)}")


@router.get("/list")
async def list_processed_pdfs():
    try:
        return get_processed_pdfs()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{filename}")
async def delete_pdf_file(filename: str):
    """
    Deletes a PDF: removes chunks from Chroma, deletes from Cloudinary,
    removes local file, and clears metadata entry.
    """
    try:
        # Check it exists in metadata first
        pdfs = get_processed_pdfs()
        if not any(p["filename"] == filename for p in pdfs):
            raise HTTPException(status_code=404, detail=f"PDF '{filename}' not found in index.")

        result = delete_pdf(filename)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete PDF: {str(e)}")
