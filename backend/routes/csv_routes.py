from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.services.csv_service import process_csv_upload, get_table_list, get_table_profile, delete_table
from backend.config import UPLOAD_DIR
from backend.models import TableProfile
import shutil
from pathlib import Path

router = APIRouter(prefix="/api/csv", tags=["CSV Analysis"])


@router.post("/upload", response_model=TableProfile)
async def upload_csv_file(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")

    temp_path = UPLOAD_DIR / file.filename
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Clean, profile, and save into PostgreSQL (Neon) / SQLite fallback
        profile = process_csv_upload(temp_path, file.filename)
        return profile
    except Exception as e:
        if temp_path.exists():
            temp_path.unlink()
        raise HTTPException(status_code=500, detail=f"Failed to process CSV file: {str(e)}")


@router.get("/tables", response_model=list)
async def list_database_tables():
    try:
        return get_table_list()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tables/{table_name}", response_model=TableProfile)
async def get_single_table_profile(table_name: str):
    try:
        return get_table_profile(table_name)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/tables/{table_name}")
async def delete_csv_table(table_name: str):
    try:
        delete_table(table_name)
        return {"status": "success", "message": f"Table '{table_name}' deleted successfully."}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete table: {str(e)}")
