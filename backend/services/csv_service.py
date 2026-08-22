import logging
import re
from pathlib import Path
import pandas as pd
from backend.config import UPLOAD_DIR
from backend.database import engine
from backend.utils.cleaning import clean_dataset
from backend.utils.profiling import generate_profile
from backend.models import TableProfile
from backend.services.cloudinary_service import upload_file_to_cloudinary, is_cloudinary_configured

logger = logging.getLogger(__name__)

def process_csv_upload(file_path: Path, filename: str) -> TableProfile:
    """
    Uploads original CSV to Cloudinary (if configured),
    reads, cleans, profiles, and saves the CSV data to SQLite.
    """
    # 1. Upload original CSV to Cloudinary
    file_url = None
    if is_cloudinary_configured():
        try:
            cloudinary_res = upload_file_to_cloudinary(
                file_path=file_path,
                folder="insight_ai/csvs",
                resource_type="raw"
            )
            file_url = cloudinary_res.get("secure_url")
            logger.info(f"Uploaded CSV {filename} to Cloudinary: {file_url}")
        except Exception as e:
            logger.error(f"Cloudinary upload failed for CSV {filename}: {e}")

    # 2. Read CSV
    df = pd.read_csv(file_path)
    
    # Generate clean table name (alphanumeric and underscores only)
    table_name = Path(filename).stem.strip().lower()
    table_name = re.sub(r'[\s\-]+', '_', table_name)
    table_name = re.sub(r'[^\w]', '', table_name)
    
    # 3. Clean dataset
    df_clean = clean_dataset(df)
    
    # 4. Store in SQLite
    # to_sql will create the table automatically or replace it
    df_clean.to_sql(table_name, con=engine, if_exists='replace', index=False)
    
    # 5. Generate profile
    profile_dict = generate_profile(df_clean, table_name)
    if file_url:
        profile_dict["file_url"] = file_url
    
    return TableProfile(**profile_dict)

def get_table_list() -> list:
    """
    Returns a list of tables currently stored in the SQLite database.
    """
    from sqlalchemy import inspect
    inspector = inspect(engine)
    return inspector.get_table_names()

def get_table_profile(table_name: str) -> TableProfile:
    """
    Generates and returns the profile of a table already in the database.
    """
    df = pd.read_sql_table(table_name, con=engine)
    profile_dict = generate_profile(df, table_name)
    return TableProfile(**profile_dict)
