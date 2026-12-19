"""Check Qdrant Cloud connectivity without creating or modifying collections.

Run from the project root: python -m backend.check_qdrant
"""
import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv


def main() -> int:
    load_dotenv(Path(__file__).resolve().parent / ".env", override=False)
    url = os.getenv("QDRANT_URL", "").strip()
    api_key = os.getenv("QDRANT_API_KEY", "").strip()
    if not url or not api_key or url.startswith("your_") or api_key.startswith("your_"):
        print("Qdrant credentials are not configured. Update QDRANT_URL and QDRANT_API_KEY in backend/.env.")
        return 1
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        print("QDRANT_URL must be an HTTPS Qdrant Cloud URL without embedded credentials.")
        return 1
    try:
        from qdrant_client import QdrantClient

        client = QdrantClient(url=url, api_key=api_key, timeout=10)
        try:
            client.get_collections()
        finally:
            client.close()
    except ImportError:
        print("qdrant-client is not installed. Install backend requirements and retry.")
        return 1
    except Exception as exc:
        # Do not print exception details: URLs and credentials may appear in them.
        print(f"Qdrant connection failed ({type(exc).__name__}). Check your URL, API key, network, and cluster status.")
        return 1
    print("Qdrant Cloud connection and authentication succeeded. No data was modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
