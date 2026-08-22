from langchain_core.tools import tool
from backend.database import execute_raw_sql
import pandas as pd

@tool
def execute_inventory_query(query: str) -> str:
    """
    Executes a SELECT SQL query on the PostgreSQL database (Neon) for inventory-related tables 
    (e.g., inventory, stocks, warehouse, products). 
    Use this tool to check inventory levels, stockouts, product details, and warehouse status.
    Use standard SQL with double-quoted identifiers if needed (e.g. SELECT * FROM "inventory" LIMIT 10).
    """
    query_upper = query.upper().strip()
    if not query_upper.startswith("SELECT"):
        return "Error: Only SELECT queries are permitted for safety reasons."
    
    # We can allow the query to run, indicating it's the inventory channel
    try:
        result = execute_raw_sql(query)
        if "rows" in result:
            rows = result["rows"]
            if not rows:
                return "No inventory data found matching this query."
            df = pd.DataFrame(rows)
            return df.to_markdown(index=False)
        else:
            return result.get("message", "Success")
    except Exception as e:
        return f"Error executing inventory query: {str(e)}"
