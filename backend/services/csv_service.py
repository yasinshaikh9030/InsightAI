import pandas as pd
from pathlib import Path
from backend.config import UPLOAD_DIR
from backend.database import engine
from backend.utils.cleaning import clean_dataset
from backend.utils.profiling import generate_profile
from backend.models import TableProfile
import re

def process_csv_upload(file_path: Path, filename: str) -> TableProfile:
    """
    Reads, cleans, profiles and saves a CSV file to the SQLite database.
    """
    # 1. Read CSV
    df = pd.read_csv(file_path)
    
    # Generate clean table name (alphanumeric and underscores only)
    table_name = Path(filename).stem.strip().lower()
    table_name = re.sub(r'[\s\-]+', '_', table_name)
    table_name = re.sub(r'[^\w]', '', table_name)
    
    # 2. Clean dataset
    df_clean = clean_dataset(df)
    
    # 3. Store in SQLite
    # to_sql will create the table automatically or replace it
    df_clean.to_sql(table_name, con=engine, if_exists='replace', index=False)
    
    # 4. Generate profile
    profile_dict = generate_profile(df_clean, table_name)
    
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
