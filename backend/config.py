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
APP_DATA_DIR = Path(os.getenv("APP_DATA_DIR", str(BASE_DIR))).expanduser()
UPLOAD_DIR = APP_DATA_DIR / "uploads"
DATABASE_DIR = APP_DATA_DIR / "database"
CHROMA_DB_DIR = APP_DATA_DIR / "chroma_db"
_default_mlflow_dir = (
    APP_DATA_DIR / "mlflow" if os.getenv("APP_DATA_DIR") else BASE_DIR.parent / "mlflow"
)
MLFLOW_DIR = Path(os.getenv("MLFLOW_DIR", str(_default_mlflow_dir))).expanduser()
MLFLOW_ARTIFACT_ROOT = Path(
    os.getenv("MLFLOW_ARTIFACT_ROOT", str(MLFLOW_DIR / "artifacts"))
).expanduser()

# Ensure directories exist
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
MLFLOW_DIR.mkdir(parents=True, exist_ok=True)
MLFLOW_ARTIFACT_ROOT.mkdir(parents=True, exist_ok=True)

# MLflow tracking configuration
MLFLOW_DB_PATH = MLFLOW_DIR / "mlflow.db"
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", f"sqlite:///{MLFLOW_DB_PATH.as_posix()}")
MLFLOW_EXPERIMENT_NAME = os.getenv("MLFLOW_EXPERIMENT_NAME", "InsightAI_LLM_Tracking")


# Database — uses Neon PostgreSQL URL from .env (DATABASE_URL).
# Falls back to local SQLite only if DATABASE_URL is not set.
_sqlite_fallback = f"sqlite:///{DATABASE_DIR / 'sales.db'}"
_raw_db_url = os.getenv("DATABASE_URL", _sqlite_fallback)
if _raw_db_url.startswith("postgres://"):
    _raw_db_url = _raw_db_url.replace("postgres://", "postgresql://", 1)
DATABASE_URL = _raw_db_url


# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Chroma Vector DB Configuration
CHROMA_API_KEY = os.getenv("CHROMA_API_KEY")
CHROMA_TENANT = os.getenv("CHROMA_TENANT")
CHROMA_DATABASE = os.getenv("CHROMA_DATABASE", "default_database")
CHROMA_CLOUD_HOST = os.getenv("CHROMA_CLOUD_HOST", "api.trychroma.com")
CHROMA_HOST = os.getenv("CHROMA_HOST")
CHROMA_PORT = int(os.getenv("CHROMA_PORT")) if os.getenv("CHROMA_PORT") else None
CHROMA_SSL = os.getenv("CHROMA_SSL", "false").lower() in ("true", "1", "yes")

# Cloudinary Configuration
CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME")
CLOUDINARY_API_KEY = os.getenv("CLOUDINARY_API_KEY")
CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET")
CLOUDINARY_URL = os.getenv("CLOUDINARY_URL")

# Models Configuration
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
