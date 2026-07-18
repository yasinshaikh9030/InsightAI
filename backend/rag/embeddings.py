from langchain_huggingface import HuggingFaceEmbeddings
from backend.config import EMBEDDING_MODEL

def get_embeddings() -> HuggingFaceEmbeddings:
    """
    Returns an instance of HuggingFaceEmbeddings.
    This runs completely locally on your computer and does not require an API key.
    """
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )
