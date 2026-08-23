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
_env_app_data = os.getenv("APP_DATA_DIR")
if _env_app_data and not (os.name == 'nt' and (_env_app_data.startswith('/app') or _env_app_data.startswith('\\app'))) and Path(_env_app_data).is_dir():
    APP_DATA_DIR = Path(_env_app_data).resolve()
else:
    APP_DATA_DIR = BASE_DIR

UPLOAD_DIR = APP_DATA_DIR / "uploads"
DATABASE_DIR = APP_DATA_DIR / "database"
CHROMA_DB_DIR = APP_DATA_DIR / "chroma_db"

# Resolve MLflow directory
if (BASE_DIR.parent / "mlflow").exists():
    _default_mlflow_dir = BASE_DIR.parent / "mlflow"
elif (APP_DATA_DIR / "mlflow").exists():
    _default_mlflow_dir = APP_DATA_DIR / "mlflow"
else:
    _default_mlflow_dir = BASE_DIR.parent / "mlflow"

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
if (MLFLOW_DIR / "mlflow.db").exists():
    MLFLOW_DB_PATH = MLFLOW_DIR / "mlflow.db"
elif (BASE_DIR.parent / "mlflow.db").exists():
    MLFLOW_DB_PATH = BASE_DIR.parent / "mlflow.db"
else:
    MLFLOW_DB_PATH = MLFLOW_DIR / "mlflow.db"

_default_tracking_uri = f"sqlite:///{MLFLOW_DB_PATH.resolve().as_posix()}"
_env_tracking_uri = os.getenv("MLFLOW_TRACKING_URI")

# Auto-correct tracking URI if pointing to a non-existent absolute path or relative sqlite path
if _env_tracking_uri and ("sqlite:///" in _env_tracking_uri):
    cleaned_path = _env_tracking_uri.replace("sqlite:///", "").strip()
    if not Path(cleaned_path).is_absolute():
        resolved = (BASE_DIR.parent / cleaned_path).resolve()
        if resolved.exists():
            MLFLOW_TRACKING_URI = f"sqlite:///{resolved.as_posix()}"
        else:
            MLFLOW_TRACKING_URI = _default_tracking_uri
    elif not Path(cleaned_path).exists() and MLFLOW_DB_PATH.exists():
        MLFLOW_TRACKING_URI = _default_tracking_uri
    else:
        MLFLOW_TRACKING_URI = _env_tracking_uri
else:
    MLFLOW_TRACKING_URI = _default_tracking_uri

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
