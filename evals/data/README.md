# Evaluation source data

CSV and PDF files uploaded through InsightAI are saved as exact original bytes in `evals/data/raw/csv/` and `evals/data/raw/pdf/`. The filename begins with its SHA-256 digest so different versions of a file are retained and identical uploads reuse the same copy. These raw files are ignored by Git.

For FinanceBench, upload the source PDFs through the application and place the benchmark question/evidence JSONL files separately under `evals/data/financebench/` so the golden examples can be verified against the original documents. For Olist, upload each CSV; its untouched input is retained under `raw/csv/`. Set `EVAL_RAW_DATA_DIR` to use another persistent directory, particularly on a hosted deployment.

These copies and their PDFs may contain sensitive or licensed material. PDF extraction is text-only and currently does not OCR scanned pages. A document with no extractable text is rejected.
