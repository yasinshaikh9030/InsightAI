"""Read-only bridge from uploaded InsightAI CSV tables to RCA dataframes."""
import re
import pandas as pd
from sqlalchemy import inspect, text

from backend.database import engine


class DatasetNotFoundError(ValueError):
    pass


def load_dataset(dataset_id: str) -> pd.DataFrame:
    """Load an existing processed CSV table without changing its contents."""
    if not re.fullmatch(r"[A-Za-z0-9_]+", dataset_id):
        raise DatasetNotFoundError("Invalid dataset identifier.")
    if not inspect(engine).has_table(dataset_id):
        raise DatasetNotFoundError(f"Dataset '{dataset_id}' was not found.")
    with engine.connect() as connection:
        return pd.read_sql_query(text(f'SELECT * FROM "{dataset_id}"'), connection)
