"""Qdrant Cloud adapter for the PDF retrieval pipeline."""
import os
from typing import List
from langchain_core.documents import Document
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models
from backend.config import QDRANT_API_KEY, QDRANT_URL
from backend.rag.embeddings import get_embeddings


def get_vector_db(collection_name: str | None = None) -> QdrantVectorStore:
    """Connect to an existing collection; never create or replace it."""
    collection_name = collection_name or os.getenv("QDRANT_COLLECTION", "insighAI_collection")
    vector_name = os.getenv("QDRANT_VECTOR_NAME", "denseVector")
    if not QDRANT_URL or not QDRANT_API_KEY:
        raise ValueError("Set QDRANT_URL and QDRANT_API_KEY in backend/.env.")
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, timeout=15)
    return QdrantVectorStore(client=client, collection_name=collection_name, embedding=get_embeddings(), vector_name=vector_name)


def add_documents_to_db(documents: List[Document], collection_name: str | None = None):
    db = get_vector_db(collection_name)
    try:
        db.add_documents(documents)
    finally:
        db.client.close()


def delete_documents_by_source(filename: str):
    db = get_vector_db()
    try:
        db.client.delete(collection_name=db.collection_name, points_selector=models.FilterSelector(filter=models.Filter(must=[models.FieldCondition(key="metadata.source", match=models.MatchValue(value=filename))])), wait=True)
    finally:
        db.client.close()


def delete_documents_by_cloudinary_url(url: str):
    """Delete only chunks belonging to the exact Cloudinary upload."""
    db = get_vector_db()
    try:
        db.client.delete(collection_name=db.collection_name, points_selector=models.FilterSelector(filter=models.Filter(must=[models.FieldCondition(key="metadata.cloudinary_url", match=models.MatchValue(value=url))])), wait=True)
    finally:
        db.client.close()
