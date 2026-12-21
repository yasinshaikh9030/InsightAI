# InsightAI evaluation plan

## Goal

Evaluate the generic InsightAI application with component-level retrieval and generation tests, followed by pipeline and regression testing. Evaluation must be reproducible, local-first, resource-conscious, and transparent about incomplete labels. Walmart PDFs and Olist tables are initial samples, not constraints on supported data.

## Agreed workflow

- Each evaluation run is stored in `evals/eval_report/index.html`, including its case details and a run comparison. Run data is embedded in that HTML file so later runs can extend it without separate TXT or JSON files.
- Use the explicitly configured Groq model as the evaluation judge. Questions, ideal answers and retrieved chunks are sent to Groq during evaluation. Do not silently fall back to another provider.
- Keep unstructured PDF and structured SQL generator evaluations separate. Use fixed supplied context for generator isolation.
- Use human-reviewed source-grounded golden cases, version datasets and report settings. Do not interpret judge scores as calibrated probabilities.
- Never delete user data or mutate production collections as an evaluation side effect. Apply explicit consent and isolation to any future test ingestion.

## Tasks

- [x] Inspect uploaded Walmart reports and Olist source CSVs.
- [x] Create an initial 20-question Walmart retrieval dataset with source, PDF page, evidence phrase and answer; automatically validate its evidence against local PDFs.
- [x] Implement retrieval experiments against the existing Qdrant collection (`k=5`, 15 questions by default; use `--limit 3` for a quick check).
- [x] Preserve the earlier 20-question dataset and add a separately versioned 15-question subset. The new subset is still concentrated on three PDF pages and requires broader human-reviewed cases.
- [x] Save a checkpoint into the HTML report after each evaluated question; allow compatible incomplete runs to resume, reuse completed results and cached retrieval for failed questions, and stop on persistent quota/access failures.
- [x] Add evaluation-only dense and optional CPU cross-encoder reranking strategies. The production retriever and existing Qdrant collection remain unchanged.
- [x] Add configurable judge pacing, a bounded HTTP 429 retry respecting short Retry-After values, and exit/resume on longer quota resets.
- [x] Consolidate retrieval strategy and terminal output into the main runner; keep the judge and shared HTML reporting separate.
- [x] Save run history and comparisons in a single HTML report; mark errors separately from failed evidence matches. Existing legacy TXT/JSON reports are left untouched.
- [x] Generate a local HTML dashboard from JSON and standalone text reports, automatically after retrieval runs and on demand for other evaluation reports.
- [x] Show per-question precision and claim recall, errors, and final averages in the terminal; use color when supported and plain text otherwise.
- [x] Add a Groq judge that derives atomic claims from each ideal answer, computes per-question precision@k and claim recall@k, then macro-averages successful cases with errors reported separately.
- [ ] Manually review the 20 questions and evidence; broaden beyond three pages and add negatives and alternative valid passages. This starter set is not the official FinanceBench benchmark.
- [ ] Capture a complete corpus/collection version and embedding/chunking settings automatically for reproducible comparisons. Current checkpoint only verifies collection name/count and golden hash; equal counts do not prove identical content.
- [ ] Label all relevant passages needed for true Precision@k and Recall@k; implement and independently validate those metrics.
- [ ] Integrate DeepEval with the explicitly configured Groq judge and add contextual precision and recall as separately named judge-based metrics.
- [x] Create an initial 10-question unstructured generator set with fixed PDF contexts and custom claim-based faithfulness and answer relevance scores using the application model and evaluation judge.
- [x] Review the initial generator baseline and replace mandatory generic insights/recommendations with concise, evidence-grounded answers. Treat agent iteration-limit messages as errors and fingerprint the generator prompt for new runs.
- [ ] Independently human-review and diversify the generator cases; add DeepEval metric integration and compare metrics with human judgments.
- [ ] Add citation evaluation; current generator runner does not score citations.
- [ ] Define a consistent citation format carrying source document and one-based PDF page, preserving the corresponding zero-based page index for FinanceBench labels.
- [ ] Evaluate citation presence, source/page validity, claim-level support, and citation coverage independently; distinguish missing citations, incorrect references, and unsupported claims. Specify how to score answers with no factual claims and unanswerable questions.
- [ ] Add human-reviewed gold references with document identifier, page, supporting passage, and acceptable alternatives; compare exact references deterministically and use the configured judge to assess whether cited evidence supports a claim.
- [ ] Verify citation identifiers survive extraction, chunking, retrieval and generation, including claims spanning multiple pages and chunks, and report failures and unavailable metadata separately.
- [ ] Create separate structured Olist generator test set and verified SQL reference answers. Note that the currently uploaded subset does not include all Olist tables.
- [ ] Add LangSmith as optional opt-in experiment tracking, including data-sharing controls.
- [ ] Add end-to-end, regression, boundary and unanswerable-question tests.
- [x] Add a PDF RAG pipeline runner that captures the actual app retriever context and calculates a custom RAG triad: context relevance, faithfulness and answer relevance.
- [ ] Diversify and human-review pipeline questions, investigate tool-routing failures, and add separate correctness, citation and regression tests.
- [ ] Review low-scoring cases and run controlled comparisons of chunk size, overlap, k and other improvements.

## Measurement notes

The runner asks the Groq judge to derive atomic claims from each ideal answer, then measures judge-based precision@k as the number of retrieved chunks judged relevant divided by k (missing slots count as irrelevant), and claim recall@k as the number of generated claims supported by retrieved chunks divided by the number of generated claims. It macro-averages successful questions; errors are excluded and reported, so incomplete runs are not a 15-question score. Claim recall is answer-claim coverage, not corpus-level Recall@k; corpus recall needs complete relevant-passage labels. Both scores depend on the judge, including its claim decomposition, and require human calibration. The earlier **evidence-hit@k** is retained as an exact-phrase diagnostic, not as precision or recall. The 15-question subset is concentrated on three pages and is not a representative benchmark.

The runner reads the live collection, which can change. Comparison files warn when run configurations or golden sets differ; until corpus versioning is added, manually verify the same collection contents and model/configuration before comparing results.

## Citations and references

Measure these separately: **citation presence** (an answer cites when expected), **reference validity** (the cited document and page exist and were supplied to the generator), **citation support** (the referenced passage supports the associated claim), and **citation coverage** (the fraction of factual claims with supporting citations). A valid page is not automatically evidence for a claim. Document and page checks should be deterministic; claim support can use a judge calibrated against human-reviewed examples. Record both the user-facing page number and the zero-based PDF index to prevent off-by-one errors. Missing provenance or an answer that appropriately abstains must not be counted as a valid citation.

The current PDF search tool returns source filename, page and chunk index to the agent, but the answer is not guaranteed to contain structured, claim-level citations. Citation evaluation and any required output-contract changes remain future tasks; the current retrieval runner does not measure citation accuracy.

## RAG pipeline triad

Install the pipeline evaluation dependency with `pip install -r evals\pipeline_level\requirements.txt` in an environment with the backend dependencies. Run `python evals\pipeline_level\run.py --limit 1` for a smoke check, then omit `--limit` for all ten questions. Resume an incomplete DeepEval run with `--resume run_NNN`. The test uses only questions from the generator golden set: it calls the real application agent and captures its actual PDF retrieval, without saving chat history or MLflow interactions. Database schema and Cloudinary may also be accessed by the agent. Cases without a PDF retrieval call are errors.

The workflow adapts `temp/rag-eval-deepeval/evals/eval_rag_pipeline.py`: DeepEval's ContextualRelevancyMetric, FaithfulnessMetric and AnswerRelevancyMetric evaluate an LLMTestCase using a Groq custom judge and a threshold of 0.7. Metrics run sequentially and are checkpointed separately in the common HTML report. DeepEval may make several judge calls per metric; the default minimum spacing is 15 seconds between requests. Empty retrieval context is not scored for context relevance or faithfulness. Averages include only scored cases and show denominators. Previous custom triad runs use different definitions and must not be compared as DeepEval scores. Citations and answer correctness are not measured by this triad; judge results require human review.

## Generator component evaluation

`componant_level/generator/golden.json` provides ten questions and fixed source-verified PDF contexts, including one insufficient-context case. `evaluate.py` constructs the application's tool-calling agent using the real `get_llm()` model and `SYSTEM_PROMPT`, substituting a fixed-context `search_pdf_documents` tool. It adds an instruction that the database tools are unavailable and this tool must be used; therefore this evaluates an isolated variant, not the exact full production agent or live retrieval. No user history or MLflow interaction is saved.

The same Groq judge helper used by retrieval makes one combined request for a list of answer statements, their context support, and question relevance. These are custom claim-based metrics inspired by the reference project's DeepEval workflow, not actual DeepEval built-in metric results. Faithfulness = supported factual statements / factual statements; relevance = relevant substantive statements / all substantive statements. Zero-denominator scores are N/A and excluded from their metric's average; counts and abstention verdicts are reported separately. Generator and judge models may be identical, so human review is important.

Run from the project root: `python evals\componant_level\generator\evaluate.py --validate-only`, then `python evals\componant_level\generator\evaluate.py --limit 2`, then `python evals\componant_level\generator\evaluate.py` for all ten. The application generator uses `GROQ_API_KEY` and `LLM_MODEL` from `backend/.env`; the judge uses `EVAL_GROQ_API_KEY` and `EVAL_GROQ_MODEL` from `evals/.env`. Context and generated answers are sent to the configured hosted models. Run history is checkpointed in the common HTML file; use `--resume run_NNN` after quota errors. A resumed case reuses its previously generated answer.

## Initial commands

From the repository root, with backend dependencies installed:

```powershell
python evals\componant_level\retrieval\run.py --validate-only
python evals\componant_level\retrieval\run.py --limit 3
python evals\componant_level\retrieval\run.py --strategy dense
python evals\componant_level\retrieval\run.py --strategy rerank
python evals\componant_level\retrieval\run.py --resume run_007
python evals\report_html.py
```

Set `EVAL_GROQ_API_KEY` in the ignored `evals/.env`. Optionally change `EVAL_GROQ_MODEL` (default `openai/gpt-oss-20b`). By default, requests are at least 15 seconds apart; use `--delay` to adjust. Rate-limited runs checkpoint and can be resumed with the printed run ID; `--max-retries` and `--max-retry-wait` control short retries. The CPU reranker downloads `cross-encoder/ms-marco-MiniLM-L-6-v2` on first use and may be slow locally. No DeepEval account is needed for this custom evaluation; DeepEval integration remains a future task. Judge failures are reported rather than silently assigned a score or sent to another provider. Groq and Ollama judge runs may not be directly comparable.

The default run evaluates 15 selected golden cases. The HTML dashboard is `evals/eval_report/index.html`; open it in a browser. New retrieval runs are saved directly in that file. Run `python evals\report_html.py` to refresh it after legacy JSON/TXT files or other evaluators' reports are added. Existing legacy reports are imported but not deleted. The dashboard is local and includes no hosted services.
