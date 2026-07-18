import pandas as pd
import numpy as np
import re

def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans the given DataFrame:
    1. Standardizes column names (lowercase, no spaces, no special characters).
    2. Strips whitespace from string fields.
    3. Infers and converts data types (numeric, dates).
    4. Handles missing values.
    5. Removes duplicate rows.
    """
    # Create a copy
    df = df.copy()
    
    # 1. Standardize column names
    clean_cols = []
    for col in df.columns:
        # Strip, convert to lower, replace spaces and dashes with underscores
        c = str(col).strip().lower()
        c = re.sub(r'[\s\-]+', '_', c)
        c = re.sub(r'[^\w]', '', c) # alphanumeric and underscore only
        clean_cols.append(c)
    df.columns = clean_cols
    
    # 2. Remove duplicate rows
    df = df.drop_duplicates().reset_index(drop=True)
    
    # 3. Clean columns based on data types
    for col in df.columns:
        # If it's an object/string column, strip and check for conversions
        if df[col].dtype == 'object':
            # Strip strings
            df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
            
            # Replace empty strings with NaN
            df[col] = df[col].replace(r'^\s*$', np.nan, regex=True)
            
            # Check if this column is mostly numeric but formatted (e.g. '$1,200.50' or '85.4%')
            sample = df[col].dropna().head(20)
            if len(sample) > 0:
                is_numeric_like = True
                for val in sample:
                    if not isinstance(val, str):
                        continue
                    # Remove currency symbols, commas, percent signs
                    stripped = re.sub(r'[\$,%\s]', '', val)
                    # Check if it matches a float/int pattern
                    if not re.match(r'^\-?\d+(\.\d+)?$', stripped):
                        is_numeric_like = False
                        break
                
                if is_numeric_like:
                    # Perform cleanup and conversion
                    df[col] = df[col].apply(lambda x: re.sub(r'[\$,%\s]', '', str(x)) if pd.notna(x) else x)
                    df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 4. Handle date conversions
        if df[col].dtype == 'object':
            # Try to convert to datetime if column name suggests date
            if 'date' in col or 'time' in col:
                try:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                except Exception:
                    pass
        
        # 5. Handle missing values based on type
        if pd.api.types.is_numeric_dtype(df[col]):
            # For numeric, fill missing with 0 or column median
            median_val = df[col].median()
            if pd.isna(median_val):
                median_val = 0
            df[col] = df[col].fillna(median_val)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            # Fill missing dates with a placeholder or forward fill
            df[col] = df[col].ffill().bfill()
        else:
            # For categoricals/objects, fill with 'Unknown'
            # Convert to standard object type to safely insert string placeholder
            df[col] = df[col].astype(object).fillna('Unknown')
                
    return df
