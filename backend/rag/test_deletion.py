import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.routes.pdf_routes import router
from backend.services.pdf_service import delete_pdf


class DocumentDeletionTests(unittest.TestCase):
    def setUp(self):
        self.pdf = {"filename": "report.pdf", "url": "https://example.com/report.pdf", "cloudinary_public_id": "insight_ai/pdfs/report", "resource_type": "image"}

    @patch("backend.services.pdf_service.cloudinary.uploader.destroy", return_value={"result": "ok"})
    @patch("backend.services.pdf_service._init_cloudinary")
    @patch("backend.services.pdf_service.delete_documents_by_cloudinary_url")
    def test_deletes_exact_document_from_both_stores(self, vectors, init, destroy):
        result = delete_pdf("report.pdf", self.pdf)
        self.assertTrue(result["deleted"])
        vectors.assert_called_once_with(self.pdf["url"])
        destroy.assert_called_once_with(self.pdf["cloudinary_public_id"], resource_type="image")

    @patch("backend.services.pdf_service.cloudinary.uploader.destroy")
    @patch("backend.services.pdf_service.delete_documents_by_cloudinary_url", side_effect=RuntimeError("unavailable"))
    def test_qdrant_failure_does_not_delete_cloudinary(self, vectors, destroy):
        with self.assertRaises(RuntimeError):
            delete_pdf("report.pdf", self.pdf)
        destroy.assert_not_called()

    @patch("backend.routes.pdf_routes.delete_pdf")
    @patch("backend.routes.pdf_routes.get_processed_pdfs")
    def test_ambiguous_names_are_not_deleted(self, listing, delete):
        listing.return_value = [self.pdf, self.pdf.copy()]
        app = FastAPI()
        app.include_router(router)
        response = TestClient(app).delete("/api/pdf/report.pdf")
        self.assertEqual(response.status_code, 409)
        delete.assert_not_called()
