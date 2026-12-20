from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.config import DATABASE_URL
import logging

logger = logging.getLogger(__name__)

# pool_pre_ping=True and pool_recycle=300 handle Neon serverless idle disconnects
_is_sqlite = DATABASE_URL.startswith("sqlite")
_engine_kwargs = {"pool_pre_ping": True}
if _is_sqlite:
    _engine_kwargs["connect_args"] = {"check_same_thread": False}
    logger.info("Using local SQLite database fallback.")
else:
    _engine_kwargs["pool_recycle"] = 300
    logger.info("Using Neon PostgreSQL cloud database.")

engine = create_engine(DATABASE_URL, **_engine_kwargs)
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
    # Use double-quoted identifiers (PostgreSQL standard, also valid in SQLite)
    with engine.connect() as conn:
        try:
            res = conn.execute(text(f'SELECT * FROM "{table_name}" LIMIT 2'))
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
    """Returns schemas for all user tables in the database."""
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
        if result.returns_rows:
            headers = list(result.keys())
            rows = [dict(zip(headers, row)) for row in result.fetchall()]
            return {"headers": headers, "rows": rows}
        else:
            conn.commit()
            return {"message": "Query executed successfully, no rows returned."}


def drop_table(table_name: str):
    """Drops a table from the database if it exists."""
    with engine.connect() as conn:
        quoted_name = conn.dialect.identifier_preparer.quote_identifier(table_name)
        conn.execute(text(f'DROP TABLE IF EXISTS {quoted_name}'))
        conn.commit()
    logger.info(f"Dropped table: {table_name}")
