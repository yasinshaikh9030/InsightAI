from backend.rag.vectordb import get_vector_db
from langchain_core.documents import Document
from typing import List

def retrieve_relevant_chunks(query: str, k: int = 5) -> List[Document]:
    """
    Queries Qdrant and returns the top k relevant text chunks.
    """
    db = get_vector_db()
    try:
        retriever = db.as_retriever(search_kwargs={"k": k})
        return retriever.invoke(query)
    finally:
        db.client.close()
