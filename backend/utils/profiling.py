import pandas as pd
import numpy as np
from typing import Dict, Any, List

def generate_profile(df: pd.DataFrame, table_name: str) -> Dict[str, Any]:
    """
    Generates a profiling dictionary from a pandas DataFrame.
    """
    row_count = len(df)
    col_count = len(df.columns)
    
    columns_profile = []
    for col in df.columns:
        series = df[col]
        null_count = int(series.isna().sum())
        null_pct = float((null_count / row_count) * 100) if row_count > 0 else 0.0
        unique_vals = series.dropna().unique()
        unique_count = int(len(unique_vals))
        
        # Sample values
        sample_vals = [val for val in series.dropna().head(10)]
        # Make sure sample values are JSON serializable
        clean_samples = []
        for v in sample_vals:
            if isinstance(v, (pd.Timestamp, np.datetime64)):
                clean_samples.append(str(v))
            elif isinstance(v, (np.integer, np.floating)):
                clean_samples.append(v.item())
            elif pd.isna(v):
                clean_samples.append(None)
            else:
                clean_samples.append(v)
                
        # Stats
        stats = {}
        col_type = "string"
        
        if pd.api.types.is_numeric_dtype(series):
            col_type = "numeric"
            stats = {
                "min": float(series.min()) if pd.notna(series.min()) else 0.0,
                "max": float(series.max()) if pd.notna(series.max()) else 0.0,
                "mean": float(series.mean()) if pd.notna(series.mean()) else 0.0,
                "median": float(series.median()) if pd.notna(series.median()) else 0.0,
                "std": float(series.std()) if pd.notna(series.std()) else 0.0
            }
        elif pd.api.types.is_datetime64_any_dtype(series):
            col_type = "datetime"
            stats = {
                "min": str(series.min()) if pd.notna(series.min()) else "",
                "max": str(series.max()) if pd.notna(series.max()) else ""
            }
        else:
            col_type = "categorical" if unique_count < 20 else "string"
            top_val = series.value_counts().idxmax() if len(series.dropna()) > 0 else None
            top_freq = int(series.value_counts().max()) if len(series.dropna()) > 0 else 0
            stats = {
                "top_value": str(top_val) if top_val is not None else "None",
                "top_frequency": top_freq
            }
            
        columns_profile.append({
            "name": col,
            "type": col_type,
            "null_count": null_count,
            "null_percentage": null_pct,
            "unique_count": unique_count,
            "sample_values": clean_samples[:5],
            "stats": stats
        })
        
    return {
        "table_name": table_name,
        "row_count": row_count,
        "column_count": col_count,
        "columns": columns_profile
    }
