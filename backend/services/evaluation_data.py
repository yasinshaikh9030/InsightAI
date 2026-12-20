"""Preserve exact uploaded source bytes for reproducible evaluations."""
import hashlib
import os
from pathlib import Path

DEFAULT_RAW_DIR = Path(__file__).resolve().parents[2] / "evals" / "data" / "raw"


def save_raw_upload(data: bytes, filename: str, category: str) -> Path:
    if category not in {"pdf", "csv"}:
        raise ValueError("Unsupported evaluation data category.")
    safe_name = Path(filename.replace("\\", "/")).name
    if not safe_name or safe_name in {".", ".."}:
        raise ValueError("Invalid filename.")
    directory = Path(os.getenv("EVAL_RAW_DATA_DIR", str(DEFAULT_RAW_DIR))) / category
    directory.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(data).hexdigest()
    target = directory / f"{digest}_{safe_name}"
    # Never overwrite an earlier upload with a different content hash.
    if not target.exists():
        with target.open("xb") as output:
            output.write(data)
    return target
