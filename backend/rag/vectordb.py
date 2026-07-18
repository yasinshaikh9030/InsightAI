from langchain_chroma import Chroma
from backend.rag.embeddings import get_embeddings
from backend.config import CHROMA_DB_DIR
from langchain_core.documents import Document
from typing import List

def get_vector_db(collection_name: str = "insight_pdf_collection") -> Chroma:
    """
    Initializes and returns the Chroma Vector DB instance.
    """
    embeddings = get_embeddings()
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
