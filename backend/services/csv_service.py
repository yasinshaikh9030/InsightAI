import json
import logging
import re
from pathlib import Path
import pandas as pd
from sqlalchemy import inspect, text
from backend.config import UPLOAD_DIR, DATABASE_DIR
from backend.database import engine, drop_table
from backend.utils.cleaning import clean_dataset, is_identifier
from backend.services.evaluation_data import save_raw_upload
from backend.utils.profiling import generate_profile
from backend.models import TableProfile
from backend.services.cloudinary_service import upload_file_to_cloudinary, is_cloudinary_configured

logger = logging.getLogger(__name__)
PROFILES_FILE = DATABASE_DIR / "table_profiles.json"
_PROFILE_CACHE = {}

def _load_profiles_cache():
    global _PROFILE_CACHE
    if not _PROFILE_CACHE and PROFILES_FILE.exists():
        try:
            with open(PROFILES_FILE, "r") as f:
                _PROFILE_CACHE = json.load(f)
        except Exception as e:
            logger.warning(f"Could not load table_profiles.json: {e}")
            _PROFILE_CACHE = {}
    return _PROFILE_CACHE

def _save_profile_to_cache(table_name: str, profile_dict: dict):
    global _PROFILE_CACHE
    _PROFILE_CACHE[table_name] = profile_dict
    try:
        with open(PROFILES_FILE, "w") as f:
            json.dump(_PROFILE_CACHE, f, indent=2)
    except Exception as e:
        logger.warning(f"Could not persist table profile: {e}")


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
    4. Generates, caches, and returns a statistical profile of the table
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
    save_raw_upload(file_path.read_bytes(), filename, "csv")
    headers = pd.read_csv(file_path, nrows=0).columns
    identifier_types = {name: "string" for name in headers if is_identifier(name)}
    df = pd.read_csv(file_path, dtype=identifier_types)
    table_name = _sanitize_table_name(filename)

    # 3. Clean dataset
    df_clean = clean_dataset(df)

    # 4. Save cleaned data to PostgreSQL (Neon) / SQLite
    df_clean.to_sql(
        table_name,
        con=engine,
        if_exists='replace',
        index=False,
        method='multi'
    )
    logger.info(f"Saved {len(df_clean)} rows to database table '{table_name}'")

    # 5. Generate and cache profile immediately from memory (sub-millisecond)
    profile_dict = generate_profile(df_clean, table_name)
    if file_url:
        profile_dict["file_url"] = file_url

    _save_profile_to_cache(table_name, profile_dict)
    return TableProfile(**profile_dict)


def get_table_list() -> list:
    """Returns a list of user tables currently stored in the database."""
    inspector = inspect(engine)
    all_tables = inspector.get_table_names()
    # Exclude internal system/migration tables
    ignored = {"alembic_version", "_prisma_migrations", "insightai_chat_history", "mlflow"}
    return [t for t in all_tables if t.lower() not in ignored and not t.startswith("mlflow_")]


def delete_table(table_name: str):
    """Drops a table from the database and clears cached profile."""
    if table_name not in get_table_list():
        raise ValueError("Dataset not found or cannot be deleted.")
    drop_table(table_name)
    _load_profiles_cache()
    global _PROFILE_CACHE
    if table_name in _PROFILE_CACHE:
        del _PROFILE_CACHE[table_name]
        try:
            with open(PROFILES_FILE, "w") as f:
                json.dump(_PROFILE_CACHE, f, indent=2)
        except Exception:
            pass


def get_table_profile(table_name: str) -> TableProfile:
    """Returns the cached profile of a table or generates it with fast SQL sampling."""
    cache = _load_profiles_cache()
    if table_name in cache:
        return TableProfile(**cache[table_name])

    # Fast SQL query with sampling to prevent 15s network latency
    with engine.connect() as conn:
        try:
            total_rows = conn.execute(text(f'SELECT COUNT(*) FROM "{table_name}"')).scalar() or 0
        except Exception:
            total_rows = conn.execute(text(f'SELECT COUNT(*) FROM {table_name}')).scalar() or 0

        try:
            df_sample = pd.read_sql_query(text(f'SELECT * FROM "{table_name}" LIMIT 3000'), con=conn)
        except Exception:
            df_sample = pd.read_sql_query(text(f'SELECT * FROM {table_name} LIMIT 3000'), con=conn)

    profile_dict = generate_profile(df_sample, table_name)
    profile_dict["row_count"] = total_rows
    _save_profile_to_cache(table_name, profile_dict)
    return TableProfile(**profile_dict)
