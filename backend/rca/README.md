# InsightAI RCA Agent

The isolated RCA feature reads an already uploaded CSV table through a read-only adapter and computes numerical evidence before generating findings. It does not use the existing chat agent or modify the upload pipeline.

`POST /api/rca/analyze` accepts `{"dataset_id":"sales_data","question":"Why did sales decrease in July?"}`. The agent detects a metric/date column, compares the requested month with the preceding month (or latest month by default), ranks dimension contributors by absolute impact, then checks available inventory, pricing, discount, quantity, order, customer, or marketing fields for the leading contributors.

Every cause distinguishes an observed fact from a possible driver. Confidence is a simple evidence-strength label, not a statistical probability. Missing columns are omitted rather than inferred. RCA currently requires a usable date column and two comparable monthly periods.

Run the backend as usual, upload a CSV in CSV Analytics, then open **RCA Agent**. Results are deterministic by default and do not need an LLM/API key. Set `RCA_ENABLE_LLM=true` and (optionally) `RCA_LLM_API_KEY` / `RCA_LLM_MODEL` to add a short, evidence-bound narrative; the numerical results and root-cause selection remain entirely data-driven.

## Public-web recommendation research

After analysis, RCA can search public guidance for the detected operational topic (such as stock availability or pricing) and show source links beside its recommended action. It sends only a generic topic query—not dataset rows, values, or entity names. This is enabled by default; set `RCA_ENABLE_WEB_RESEARCH=false` to disable it, and use `RCA_WEB_SEARCH_TIMEOUT` (seconds, default `4`) to control the request timeout. Public guidance supports implementation decisions but never changes or proves the data-derived root cause.
