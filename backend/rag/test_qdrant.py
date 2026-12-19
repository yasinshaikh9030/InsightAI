import unittest
from unittest.mock import patch

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models

from backend.rag.vectordb import delete_documents_by_source


class FakeEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [[1.0, 0.0] for _ in texts]

    def embed_query(self, text):
        return [1.0, 0.0]


class QdrantIntegrationTest(unittest.TestCase):
    def test_insert_search_and_source_deletion(self):
        client = QdrantClient(":memory:")
        client.create_collection("test", vectors_config={"denseVector": models.VectorParams(size=2, distance=models.Distance.COSINE)})
        db = QdrantVectorStore(client=client, collection_name="test", embedding=FakeEmbeddings(), vector_name="denseVector")
        db.add_documents([Document(page_content="test document", metadata={"source": "test.pdf"})])
        self.assertEqual(db.similarity_search("test")[0].metadata["source"], "test.pdf")
        with patch("backend.rag.vectordb.get_vector_db", return_value=db), patch.object(client, "close"):
            delete_documents_by_source("test.pdf")
        self.assertEqual(db.similarity_search("test"), [])
        client.close()


if __name__ == "__main__":
    unittest.main()
