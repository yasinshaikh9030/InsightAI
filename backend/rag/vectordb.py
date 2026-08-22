import os
import logging
from pathlib import Path
from typing import List, Optional
import chromadb
from chromadb.errors import ChromaError
from langchain_chroma import Chroma
from langchain_core.documents import Document
from backend.rag.embeddings import get_embeddings
from backend.config import CHROMA_DB_DIR
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

def _get_chroma_env():
    base_dir = Path(__file__).resolve().parent.parent
    dotenv_path = base_dir / ".env"
    if dotenv_path.exists():
        load_dotenv(dotenv_path, override=True)
    
    return {
        "api_key": os.getenv("CHROMA_API_KEY"),
        "tenant": os.getenv("CHROMA_TENANT"),
        "database": os.getenv("CHROMA_DATABASE", "default_database"),
        "cloud_host": os.getenv("CHROMA_CLOUD_HOST", "api.trychroma.com"),
        "host": os.getenv("CHROMA_HOST"),
        "port": int(os.getenv("CHROMA_PORT")) if os.getenv("CHROMA_PORT") else None,
        "ssl": os.getenv("CHROMA_SSL", "false").lower() in ("true", "1", "yes")
    }

def get_chroma_client() -> Optional[chromadb.api.ClientAPI]:
    """
    Returns a Chroma CloudClient or HttpClient if cloud/remote credentials are configured,
    or None to use local persistent directory storage.
    """
    env = _get_chroma_env()

    if env["api_key"] and env["tenant"]:
        logger.info(f"Connecting to Chroma Cloud (Tenant: {env['tenant']}, Database: {env['database']})")
        try:
            client = chromadb.CloudClient(
                tenant=env["tenant"],
                database=env["database"],
                api_key=env["api_key"],
                cloud_host=env["cloud_host"]
            )
            # Test authentication
            client.get_user_identity()
            return client
        except ChromaError as ce:
            error_msg = f"Chroma Cloud authentication error: {ce}. Please verify CHROMA_TENANT, CHROMA_API_KEY, and CHROMA_DATABASE in backend/.env"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from ce
        except Exception as e:
            error_msg = f"Failed to connect to Chroma Cloud: {e}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e

    elif env["host"]:
        logger.info(f"Connecting to Remote Chroma Host at {env['host']}:{env['port'] or 8000}")
        headers = {}
        if env["api_key"]:
            headers["x-chroma-token"] = env["api_key"]
        try:
            return chromadb.HttpClient(
                host=env["host"],
                port=env["port"] or (443 if env["ssl"] else 8000),
                ssl=env["ssl"],
                headers=headers if headers else None,
                tenant=env["tenant"] or "default_tenant",
                database=env["database"] or "default_database"
            )
        except Exception as e:
            logger.error(f"Failed to connect to Remote Chroma host: {e}")
            raise RuntimeError(f"Failed to connect to Chroma host: {e}") from e

    return None

def get_vector_db(collection_name: str = "insight_pdf_collection") -> Chroma:
    """
    Initializes and returns the Chroma Vector DB instance.
    Uses Chroma Cloud if credentials are provided in .env, otherwise uses local persist directory.
    """
    embeddings = get_embeddings()
    client = get_chroma_client()
    
    if client is not None:
        return Chroma(
            client=client,
            collection_name=collection_name,
            embedding_function=embeddings
        )
    
    return Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DB_DIR)
    )

def add_documents_to_db(documents: List[Document], collection_name: str = "insight_pdf_collection"):
    """
    Adds chunks of text (Documents) to the Chroma Vector DB.
    """
    db = get_vector_db(collection_name)
    db.add_documents(documents)
