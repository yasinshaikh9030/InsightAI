import os
from pathlib import Path
from dotenv import load_dotenv
# Root directory of the backend
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from the backend directory explicitly
dotenv_path = BASE_DIR / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path)
else:
    load_dotenv()  # Fallback to standard cwd lookups


# Directory settings
UPLOAD_DIR = BASE_DIR / "uploads"
DATABASE_DIR = BASE_DIR / "database"
CHROMA_DB_DIR = BASE_DIR / "chroma_db"
MLFLOW_DIR = BASE_DIR.parent / "mlflow"

# Ensure directories exist
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
MLFLOW_DIR.mkdir(parents=True, exist_ok=True)

# MLflow tracking configuration
MLFLOW_DB_PATH = MLFLOW_DIR / "mlflow.db"
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", f"sqlite:///{MLFLOW_DB_PATH.as_posix()}")
MLFLOW_EXPERIMENT_NAME = os.getenv("MLFLOW_EXPERIMENT_NAME", "InsightAI_LLM_Tracking")


# Database path
SQLITE_DB_PATH = DATABASE_DIR / "sales.db"
DATABASE_URL = f"sqlite:///{SQLITE_DB_PATH}"

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Models Configuration
LLM_MODEL = "llama-3.3-70b-versatile"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
