from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_table_schema(table_name: str) -> str:
    """Returns a textual description of the table schema for LLM context."""
    inspector = inspect(engine)
    if not inspector.has_table(table_name):
        return f"Table '{table_name}' does not exist."
    
    columns = inspector.get_columns(table_name)
    schema_info = [f"Table: {table_name}"]
    for col in columns:
        col_type = str(col['type'])
        nullable = "NULL" if col['nullable'] else "NOT NULL"
        schema_info.append(f"  - {col['name']} ({col_type}) {nullable}")
    
    # Get a sample of 2 rows to help the agent understand the values
    with engine.connect() as conn:
        try:
            res = conn.execute(text(f"SELECT * FROM `{table_name}` LIMIT 2"))
            rows = res.fetchall()
            if rows:
                schema_info.append("Sample data:")
                schema_info.append(f"  Headers: {list(res.keys())}")
                for row in rows:
                    schema_info.append(f"  Row: {list(row)}")
        except Exception as e:
            schema_info.append(f"Could not retrieve sample data: {e}")
            
    return "\n".join(schema_info)

def get_all_tables_schemas() -> str:
    """Returns schemas for all tables in the SQLite database."""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    if not tables:
        return "No tables exist in the database yet. Instruct the user to upload a CSV."
    
    schemas = []
    for table in tables:
        schemas.append(get_table_schema(table))
        schemas.append("-" * 30)
    return "\n".join(schemas)

def execute_raw_sql(query: str):
    """Executes a SELECT query and returns headers and data rows."""
    with engine.connect() as conn:
        result = conn.execute(text(query))
        # Check if query returns rows
        if result.returns_rows:
            headers = list(result.keys())
            rows = [dict(zip(headers, row)) for row in result.fetchall()]
            return {"headers": headers, "rows": rows}
        else:
            conn.commit()
            return {"message": "Query executed successfully, no rows returned."}
