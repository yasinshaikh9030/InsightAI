from backend.rag.vectordb import get_vector_db
from langchain_core.documents import Document
from typing import List

def retrieve_relevant_chunks(query: str, k: int = 5) -> List[Document]:
    """
    Queries ChromaDB and returns the top k relevant text chunks.
    """
    db = get_vector_db()
    retriever = db.as_retriever(search_kwargs={"k": k})
    return retriever.invoke(query)
