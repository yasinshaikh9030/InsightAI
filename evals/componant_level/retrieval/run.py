"""Run resumable, read-only retrieval experiments and save progress in HTML."""
import argparse
import hashlib
import json
import os
import random
import re
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import fitz
from dotenv import dotenv_values
from judge import JudgeAccessError, JudgeRateLimitError, evaluate as judge_retrieval

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from evals.report_html import generate_report, load_history

HERE = Path(__file__).resolve().parent
REPORTS = ROOT / "evals" / "eval_report"
GOLDEN = HERE / "golden_15.json"


def enable_color():
    if "NO_COLOR" in os.environ or not sys.stdout.isatty():
        return False
    if os.name != "nt":
        return True
    try:
        import ctypes
        kernel = ctypes.windll.kernel32
        handle, mode = kernel.GetStdHandle(-11), ctypes.c_uint()
        return bool(kernel.GetConsoleMode(handle, ctypes.byref(mode)) and kernel.SetConsoleMode(handle, mode.value | 4))
    except (AttributeError, OSError):
        return False


COLOR_ENABLED = enable_color()


def color(text, tone):
    codes = {"cyan": "36", "green": "32", "yellow": "33", "red": "31", "bold": "1"}
    return f"\033[{codes[tone]}m{text}\033[0m" if COLOR_ENABLED else str(text)


def percentage(value):
    return "N/A" if value is None else f"{value:.1%}"


def print_start(name, total, k, model):
    print(color(f"\n{name} | {total} questions | top {k} | judge: {model}", "cyan"), flush=True)


def print_progress(index, total, case_id):
    print(color(f"[{index}/{total}] {case_id} - retrieving and judging...", "cyan"), flush=True)


def print_case(index, total, case_id, k, precision, recall):
    print(f"{color(f'[{index}/{total}] {case_id}', 'green')}  Precision@{k}: {percentage(precision)}  |  Claim recall@{k}: {percentage(recall)}", flush=True)


def print_error(index, total, case_id, error_type):
    print(color(f"[{index}/{total}] {case_id} - ERROR: {error_type} (see report)", "red"), flush=True)


def print_summary(run):
    k = run["k"]
    print(color("\n--- Evaluation summary ---", "bold"))
    print(f"Completed: {run['completed']}/{run['limit']}  |  Errors: {run['errors']}")
    print(color(f"Average precision@{k}:    {percentage(run['average_precision_at_k'])}", "green"))
    print(color(f"Average claim recall@{k}: {percentage(run['average_claim_recall_at_k'])}", "cyan"))
    if not run["complete_all_questions"]:
        print(color("Incomplete run: averages use only successful questions.", "yellow"))


def retrieve(db, query, k, strategy="dense", candidate_count=20, reranker=None):
    """Retrieve candidates and optionally rerank them; never write to Qdrant."""
    start = time.perf_counter()
    rows = db.similarity_search_with_score(query, k=k if strategy == "dense" else max(k, candidate_count))
    candidates = [{"document": doc, "original_rank": i, "similarity_score": float(score)} for i, (doc, score) in enumerate(rows, 1)]
    if strategy == "rerank":
        if reranker is None:
            raise ValueError("Reranker is not initialized.")
        scores = reranker.predict([(query, item["document"].page_content) for item in candidates]) if candidates else []
        for item, score in zip(candidates, scores):
            item["reranking_score"] = float(score)
        candidates.sort(key=lambda item: item["reranking_score"], reverse=True)
    for index, item in enumerate(candidates, 1):
        item["final_rank"] = index
    return candidates[:k], time.perf_counter() - start


def normalize(text):
    return re.sub(r"\s+", " ", str(text)).strip().casefold()


def validate(cases):
    problems = []
    for case in cases:
        path = ROOT / "evals" / "data" / "financebench" / case["source"]
        if not path.is_file():
            problems.append(f"{case['id']}: missing {path.name}")
            continue
        with fitz.open(path) as pdf:
            page = case["page_number"] - 1
            if page < 0 or page >= len(pdf) or normalize(case["evidence"]) not in normalize(pdf[page].get_text()):
                problems.append(f"{case['id']}: evidence not found on PDF page {case['page_number']}")
    return problems


def summarize(run):
    cases = run["cases"]
    valid = [case for case in cases if case["status"] == "ok"]
    run["completed"] = len(valid)
    run["errors"] = sum(case["status"] == "error" for case in cases)
    run["pending"] = run["limit"] - len(valid) - run["errors"]
    run["evidence_hit_at_k"] = statistics.mean(case["evidence_hit"] for case in valid) if valid else None
    run["average_precision_at_k"] = statistics.mean(case["precision_at_k"] for case in valid) if valid else None
    run["average_claim_recall_at_k"] = statistics.mean(case["claim_recall_at_k"] for case in valid) if valid else None
    run["complete_all_questions"] = len(valid) == run["limit"]


def judge_with_retry(case, documents, args, api_key, entry):
    for attempt in range(args.max_retries + 1):
        entry["judge_attempts"] = entry.get("judge_attempts", 0) + 1
        try:
            return judge_retrieval(case["question"], case["ideal_answer"], documents, args.k, api_key=api_key, model=args.judge_model, timeout=args.judge_timeout)
        except JudgeRateLimitError as exc:
            delay = exc.retry_after if exc.retry_after is not None else min(30, 5 * (2 ** attempt) + random.uniform(0, 1))
            if attempt >= args.max_retries or delay > args.max_retry_wait:
                raise
            print(f"Groq rate limited; retrying in {delay:.1f}s ({attempt + 1}/{args.max_retries}).", flush=True)
            time.sleep(delay)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None, help="Maximum questions (default 15)")
    parser.add_argument("--k", type=int, default=None, help="Final chunks per question (default 5)")
    parser.add_argument("--strategy", choices=("dense", "rerank"), default=None, help="Retrieval strategy (default dense)")
    parser.add_argument("--candidates", type=int, default=None, help="Candidates before reranking (default 20)")
    parser.add_argument("--resume", help="Resume an incomplete run ID, e.g. run_007")
    parser.add_argument("--judge-model", default=None)
    parser.add_argument("--judge-timeout", type=int, default=90)
    parser.add_argument("--delay", type=float, default=15, help="Seconds between judge calls (default 15)")
    parser.add_argument("--max-retries", type=int, default=1, help="Maximum retries for HTTP 429 (default 1)")
    parser.add_argument("--max-retry-wait", type=float, default=30, help="Stop and resume later if Retry-After exceeds this many seconds")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if args.delay < 0 or args.max_retries < 0 or args.max_retry_wait < 0 or args.max_retry_wait > 60 or args.judge_timeout < 1:
        parser.error("Delay and retry values must be non-negative; max retry wait must be at most 60 seconds.")
    data = json.loads(GOLDEN.read_text(encoding="utf-8"))
    cases = data["cases"]
    problems = validate(cases)
    if problems:
        print("Golden dataset validation failed:\n" + "\n".join(problems), file=sys.stderr)
        return 1
    print(f"Validated {len(cases)} golden evidence passages against the local PDFs.")
    if args.validate_only:
        return 0
    env = dotenv_values(ROOT / "evals" / ".env")
    api_key = os.getenv("EVAL_GROQ_API_KEY") or env.get("EVAL_GROQ_API_KEY")
    if not api_key or api_key == "replace_with_your_groq_api_key":
        print("Set EVAL_GROQ_API_KEY in evals/.env before starting an evaluation.", file=sys.stderr)
        return 1
    REPORTS.mkdir(parents=True, exist_ok=True)
    history = load_history(REPORTS)
    digest = hashlib.sha256(GOLDEN.read_bytes()).hexdigest()
    if args.resume:
        run = history.get(f"{args.resume}.json")
        if not isinstance(run, dict) or run.get("format_version") != 2:
            print("Run not found or predates resumable evaluations.", file=sys.stderr)
            return 1
        if run.get("complete_all_questions"):
            print("This run is already complete; start a new run for another experiment.")
            return 0
        if run["golden_sha256"] != digest:
            print("The golden dataset changed; refusing to resume an incompatible run.", file=sys.stderr)
            return 1
        for key in ("k", "strategy", "candidates", "limit", "judge_model"):
            supplied = getattr(args, key)
            if supplied is not None and supplied != run[key]:
                print(f"Cannot resume with a different {key}.", file=sys.stderr)
                return 1
            setattr(args, key, run[key])
        name = run["run"]
        run.pop("setup_error", None)
    else:
        args.limit = args.limit if args.limit is not None else 15
        args.k = args.k if args.k is not None else 5
        args.strategy = args.strategy or "dense"
        args.candidates = args.candidates if args.candidates is not None else 20
        args.judge_model = args.judge_model or os.getenv("EVAL_GROQ_MODEL") or env.get("EVAL_GROQ_MODEL") or "openai/gpt-oss-20b"
        if args.limit < 1 or args.limit > len(cases) or args.k < 1 or args.candidates < args.k:
            parser.error("Use 1-15 questions, positive k, and candidates >= k.")
        existing = [int(m.group(1)) for key in history if (m := re.fullmatch(r"run_(\d+)\.json", key))]
        name = f"run_{max(existing, default=0) + 1:03d}"
        run = {"format_version": 2, "run": name, "created_utc": datetime.now(timezone.utc).isoformat(), "k": args.k, "limit": args.limit, "strategy": args.strategy, "candidates": args.candidates, "golden_sha256": digest, "judge_provider": "groq", "judge_model": args.judge_model, "metrics_definition": "Judge precision@k = relevant retrieved chunks / k. Claim recall@k = supported ideal-answer claims / judge-generated claims; not corpus-level recall. Evidence hit is exact reference matching, not semantic relevance.", "cases": []}
        summarize(run)
        generate_report(REPORTS, new_run=run)
    print_start(name, args.limit, args.k, f"{args.judge_model} / {args.strategy}")
    db = None
    last_request = None
    try:
        from backend.rag.vectordb import get_vector_db
        from langchain_core.documents import Document
        db = get_vector_db()
        collection_count = db.client.count(db.collection_name, exact=True).count
        if "collection_count" in run and run["collection_count"] != collection_count:
            raise ValueError("Qdrant collection count changed; start a new run. Equal counts do not guarantee identical data.")
        run["collection_name"] = db.collection_name
        run["collection_count"] = collection_count
        run["corpus_note"] = "Collection count is not a full snapshot; verify corpus and embedding configuration did not change."
        reranker = None
        if args.strategy == "rerank":
            from sentence_transformers import CrossEncoder
            reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", device="cpu")
            run["reranker_model"] = "cross-encoder/ms-marco-MiniLM-L-6-v2"
        indexed = {item["id"]: item for item in run["cases"]}
        for index, case in enumerate(cases[:args.limit], 1):
            if indexed.get(case["id"], {}).get("status") == "ok":
                continue
            print_progress(index, args.limit, case["id"])
            entry = indexed.get(case["id"], {"id": case["id"], "question": case["question"], "ideal_answer": case["ideal_answer"], "expected_source": case["source"], "expected_page": case["page_number"]})
            stop = False
            try:
                if "retrieved" in entry:
                    docs = [Document(page_content=item["text"], metadata={"source": item["source"], "page_number": item["page"]}) for item in entry["retrieved"]]
                else:
                    candidates, elapsed = retrieve(db, case["question"], args.k, args.strategy, args.candidates, reranker)
                    docs = [item["document"] for item in candidates]
                    entry["retrieval_seconds"] = round(elapsed, 3)
                    entry["retrieved"] = [{"source": item["document"].metadata.get("source"), "page": item["document"].metadata.get("page_number"), "source_index": item["document"].metadata.get("source_index"), "text": item["document"].page_content, "original_rank": item["original_rank"], "similarity_score": item["similarity_score"], "reranking_score": item.get("reranking_score"), "final_rank": item["final_rank"]} for item in candidates]
                    entry["evidence_hit"] = any(doc.metadata.get("source") == case["source"] and doc.metadata.get("page_number") == case["page_number"] and normalize(case["evidence"]) in normalize(doc.page_content) for doc in docs)
                if last_request is not None:
                    pause = args.delay - (time.monotonic() - last_request)
                    if pause > 0:
                        print(f"Waiting {pause:.1f}s before the next judge request...", flush=True)
                        time.sleep(pause)
                last_request = time.monotonic()
                judge_start = time.perf_counter()
                result = judge_with_retry(case, docs, args, api_key, entry)
                entry.update(result, status="ok", judge_seconds=round(time.perf_counter() - judge_start, 3))
                entry.pop("error", None)
                print_case(index, args.limit, case["id"], args.k, entry["precision_at_k"], entry["claim_recall_at_k"])
            except Exception as exc:
                entry.update({"status": "error", "error": f"{type(exc).__name__}: {exc}"})
                print_error(index, args.limit, case["id"], type(exc).__name__)
                stop = isinstance(exc, (JudgeAccessError, JudgeRateLimitError))
            if case["id"] not in indexed:
                run["cases"].append(entry)
                indexed[case["id"]] = entry
            summarize(run)
            generate_report(REPORTS, new_run=run, update_run=True)
            if stop:
                print(f"Stopped on a judge access/quota error. Resume with --resume {name} after resolving it.", file=sys.stderr)
                break
    except Exception as exc:
        run["setup_error"] = f"{type(exc).__name__}: {exc}"
        print(f"Setup failed: {type(exc).__name__}: {exc}", file=sys.stderr)
    finally:
        if db is not None:
            db.client.close()
        summarize(run)
        print_summary(run)
        run["recommendations"] = ["Review missed reference evidence and judge verdicts; other pages may also be relevant.", "Compare dense and rerank using the same questions, judge, k and unchanged collection.", "Consider a separate chunking experiment only if errors point to chunk boundaries or extraction."]
        try:
            print(f"HTML report: {generate_report(REPORTS, new_run=run, update_run=True)}")
        except Exception as exc:
            print(f"HTML report update failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 1
    return 0 if run["complete_all_questions"] and not run.get("setup_error") else 1


if __name__ == "__main__":
    raise SystemExit(main())
