"""Conservative CSV normalization: preserve observations and missing values."""
import re
import pandas as pd


def is_identifier(column: str) -> bool:
    name = re.sub(r"[^a-z0-9]+", "_", str(column).lower()).strip("_")
    return name == "id" or name.endswith("_id") or "zip_code" in name or "zipcode" in name or "postal_code" in name


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [re.sub(r"[^\w]", "", re.sub(r"[\s\-]+", "_", str(col).strip().lower())) for col in df.columns]
    if any(not col for col in df.columns) or df.columns.duplicated().any():
        raise ValueError("Column names must remain unique and nonempty after normalization.")
    for col in df.columns:
        if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].map(lambda value: value.strip() if isinstance(value, str) else value)
            df[col] = df[col].replace(r"^\s*$", None, regex=True)
            if is_identifier(col):
                continue
            if "date" in col or "timestamp" in col:
                original = df[col]
                parsed = pd.to_datetime(original, errors="coerce")
                # Never silently destroy invalid/non-date values.
                if parsed.notna().sum() == original.notna().sum() and original.notna().any():
                    df[col] = parsed
                continue
            nonnull = df[col].dropna()
            if len(nonnull) and nonnull.map(lambda value: isinstance(value, str) and bool(re.fullmatch(r"-?\d+(?:\.\d+)?", value))).all():
                df[col] = pd.to_numeric(df[col], errors="raise")
    return df
