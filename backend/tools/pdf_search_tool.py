from langchain_core.tools import tool
from backend.rag.retriever import retrieve_relevant_chunks

@tool
def search_pdf_documents(query: str) -> str:
    """
    Searches the uploaded PDF documents (RAG) for text segments matching the query.
    Returns the most relevant text chunks. Use this tool when the user's question 
    is about uploaded PDF files, policies, reports, text, or unstructured data.
    """
    try:
        chunks = retrieve_relevant_chunks(query, k=5)
        if not chunks:
            return "No matching content found in the PDF documents."
        
        formatted = []
        for i, chunk in enumerate(chunks):
            formatted.append(f"--- Chunk {i+1} (Source: {chunk.metadata.get('source', 'Unknown')}, Page: {chunk.metadata.get('page_number', 'Unknown')}, Source Index: {chunk.metadata.get('source_index')}) ---\n{chunk.page_content}")
        return "\n\n".join(formatted)
    except Exception as e:
        return f"Error searching PDF documents: {str(e)}"
