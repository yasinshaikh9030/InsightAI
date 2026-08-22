import logging
import re
from pathlib import Path
import pandas as pd
from backend.config import UPLOAD_DIR
from backend.database import engine, drop_table
from backend.utils.cleaning import clean_dataset
from backend.utils.profiling import generate_profile
from backend.models import TableProfile
from backend.services.cloudinary_service import upload_file_to_cloudinary, is_cloudinary_configured

logger = logging.getLogger(__name__)


def _sanitize_table_name(filename: str) -> str:
    """Converts a filename to a valid PostgreSQL/SQLite table name."""
    name = Path(filename).stem.strip().lower()
    name = re.sub(r'[\s\-]+', '_', name)
    name = re.sub(r'[^\w]', '', name)
    return name


def process_csv_upload(file_path: Path, filename: str) -> TableProfile:
    """
    Processes a CSV upload end-to-end:
    1. Uploads original file to Cloudinary (raw storage)
    2. Reads and cleans the CSV with pandas
    3. Saves the cleaned data into the Neon PostgreSQL (or SQLite fallback) database
    4. Generates and returns a statistical profile of the table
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
            logger.info(f"Uploaded CSV '{filename}' to Cloudinary: {file_url}")
        except Exception as e:
            logger.error(f"Cloudinary upload failed for CSV '{filename}': {e}")

    # 2. Read CSV
    df = pd.read_csv(file_path)
    table_name = _sanitize_table_name(filename)

    # 3. Clean dataset
    df_clean = clean_dataset(df)

    # 4. Save cleaned data to PostgreSQL (Neon) / SQLite
    # 'replace' drops and recreates the table, which is safe for re-uploads.
    # method='multi' uses INSERT INTO ... VALUES (row1), (row2), ... for efficiency on PG.
    df_clean.to_sql(
        table_name,
        con=engine,
        if_exists='replace',
        index=False,
        method='multi'
    )
    logger.info(f"Saved {len(df_clean)} rows to database table '{table_name}'")

    # 5. Generate profile
    profile_dict = generate_profile(df_clean, table_name)
    if file_url:
        profile_dict["file_url"] = file_url

    return TableProfile(**profile_dict)


def get_table_list() -> list:
    """Returns a list of tables currently stored in the database."""
    from sqlalchemy import inspect
    inspector = inspect(engine)
    return inspector.get_table_names()


def delete_table(table_name: str):
    """Drops a table from the database."""
    drop_table(table_name)


def get_table_profile(table_name: str) -> TableProfile:
    """Generates and returns the profile of an existing table."""
    df = pd.read_sql_table(table_name, con=engine)
    profile_dict = generate_profile(df, table_name)
    return TableProfile(**profile_dict)
