from langchain_core.tools import tool
from backend.database import get_all_tables_schemas, execute_raw_sql
import pandas as pd
import json


@tool
def get_db_schema() -> str:
    """
    Returns the schema of all tables available in the PostgreSQL database (Neon),
    along with sample rows for each table. Use this tool to discover
    what tables, columns, and data are available before writing SQL queries.
    """
    return get_all_tables_schemas()


@tool
def execute_sales_query(query: str) -> str:
    """
    Executes a SELECT SQL query on the PostgreSQL database for sales-related tables
    (e.g., sales, transactions, revenue, customer orders).
    Use this tool to aggregate sales figures, find top products, check regional revenues, etc.
    Use standard SQL with double-quoted identifiers if needed (e.g. SELECT * FROM "sales" LIMIT 10).
    """
    query_upper = query.upper().strip()
    if not query_upper.startswith("SELECT"):
        return "Error: Only SELECT queries are permitted for safety reasons."

    try:
        result = execute_raw_sql(query)
        if "rows" in result:
            rows = result["rows"]
            if not rows:
                return "No sales data found matching this query."
            df = pd.DataFrame(rows)
            return df.to_markdown(index=False)
        else:
            return result.get("message", "Success")
    except Exception as e:
        return f"Error executing sales query: {str(e)}"
