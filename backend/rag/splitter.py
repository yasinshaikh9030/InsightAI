from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from typing import List

def split_document_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[Document]:
    """
    Splits the extracted text into Document objects using RecursiveCharacterTextSplitter.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len
    )
    
    chunks = splitter.split_text(text)
    
    # Wrap in LangChain Document objects
    documents = [Document(page_content=chunk, metadata={"source_index": i}) for i, chunk in enumerate(chunks)]
    return documents


def split_document_pages(pages: list[dict], chunk_size: int = 1000, chunk_overlap: int = 200) -> List[Document]:
    """Split within each page so evidence remains traceable to its source page."""
    documents = []
    for page in pages:
        for chunk in split_document_text(page["text"], chunk_size, chunk_overlap):
            chunk.metadata.update({"source_index": len(documents), "page_index": page["page_index"], "page_number": page["page_number"]})
            documents.append(chunk)
    return documents
