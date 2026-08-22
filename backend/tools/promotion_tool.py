from langchain_core.tools import tool
from backend.database import execute_raw_sql
import pandas as pd

@tool
def execute_promotion_query(query: str) -> str:
    """
    Executes a SELECT SQL query on the PostgreSQL database (Neon) for promotion-related tables 
    (e.g., promotions, campaigns, discounts, ads, marketing).
    Use this tool to check campaign effectiveness, discount performance, and promotional metrics.
    Use standard SQL with double-quoted identifiers if needed (e.g. SELECT * FROM "promotions" LIMIT 10).
    """
    query_upper = query.upper().strip()
    if not query_upper.startswith("SELECT"):
        return "Error: Only SELECT queries are permitted for safety reasons."
    
    try:
        result = execute_raw_sql(query)
        if "rows" in result:
            rows = result["rows"]
            if not rows:
                return "No promotion data found matching this query."
            df = pd.DataFrame(rows)
            return df.to_markdown(index=False)
        else:
            return result.get("message", "Success")
    except Exception as e:
        return f"Error executing promotion query: {str(e)}"
