import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fitz
import pandas as pd

from backend.rag.loader import extract_pages_from_bytes
from backend.rag.splitter import split_document_pages
from backend.services.evaluation_data import save_raw_upload
from backend.utils.cleaning import clean_dataset, is_identifier


class PreprocessingTests(unittest.TestCase):
    def test_csv_retains_duplicate_rows_missing_values_and_identifiers(self):
        csv = "customer_id,customer_zip_code_prefix,order_status,price\n001,01234,delivered,12.5\n001,01234,delivered,12.5\n002,00010,,\n"
        headers = pd.read_csv(io.StringIO(csv), nrows=0).columns
        data = pd.read_csv(io.StringIO(csv), dtype={col: "string" for col in headers if is_identifier(col)})
        result = clean_dataset(data)
        self.assertEqual(len(result), 3)
        self.assertEqual(result.loc[0, "customer_id"], "001")
        self.assertEqual(result.loc[0, "customer_zip_code_prefix"], "01234")
        self.assertTrue(pd.isna(result.loc[2, "price"]))
        self.assertTrue(pd.isna(result.loc[2, "order_status"]))

    def test_pdf_pages_have_traceable_metadata_and_no_fabricated_text(self):
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 72), "Finance evidence first page")
        doc.new_page()
        pdf = doc.tobytes()
        doc.close()
        pages = extract_pages_from_bytes(pdf)
        chunks = split_document_pages(pages)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].metadata["page_index"], 0)
        self.assertEqual(chunks[0].metadata["page_number"], 1)
        self.assertNotIn("Scanned page", chunks[0].page_content)

    def test_raw_upload_is_exact_and_distinct_versions_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"EVAL_RAW_DATA_DIR": directory}):
            first = save_raw_upload(b"first", "data.csv", "csv")
            second = save_raw_upload(b"second", "data.csv", "csv")
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_bytes(), b"first")
            self.assertEqual(second.read_bytes(), b"second")
            self.assertTrue(Path(first).is_relative_to(directory))
