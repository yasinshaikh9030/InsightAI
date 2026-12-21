"""Evaluate the real InsightAI PDF RAG pipeline with the reference DeepEval RAG triad."""
import argparse
import contextlib
import hashlib
import json
import os
import re
import statistics
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from evals.pipeline_level.reference_metrics import GroqJudge, build_metrics, build_test_case
from evals.componant_level.retrieval.judge import JudgeAccessError, JudgeRateLimitError
from evals.report_html import generate_report, load_history

GOLDEN = ROOT / "evals" / "componant_level" / "generator" / "golden.json"
REPORTS = ROOT / "evals" / "eval_report"
METRICS = ("context_relevance", "faithfulness", "answer_relevance")


def run_pipeline(question):
    """Run the application's own agent and observe the actual PDF tool output.

    Suppress only chat-history and MLflow side effects; retrieval, agent tools,
    application prompt, model, and response processing remain in use.
    """
    import backend.services.llm_service as app
    import backend.tools.pdf_search_tool as pdf_tool

    captured, queries, failures = [], [], []
    original_retrieve = pdf_tool.retrieve_relevant_chunks

    def observe(query, k=5):
        queries.append(query)
        try:
            chunks = original_retrieve(query, k=k)
        except Exception as exc:
            failures.append(type(exc).__name__)
            raise
        for chunk in chunks:
            captured.append({"query": query, "text": chunk.page_content, "source": chunk.metadata.get("source"), "page": chunk.metadata.get("page_number"), "source_index": chunk.metadata.get("source_index")})
        return chunks

    # The production agent's verbose console callback prints every document
    # chunk and can fail on Windows code pages. The HTML report records the
    # captured chunks; keep the terminal focused on evaluation progress.
    with open(os.devnull, "w", encoding="utf-8") as quiet, contextlib.redirect_stdout(quiet), patch.object(pdf_tool, "retrieve_relevant_chunks", side_effect=observe), patch.object(app, "load_chat_history", return_value=[]), patch.object(app, "save_chat_message"), patch.object(app, "log_llm_interaction"):
        result = app.run_analytics_agent(question, session_id=f"eval-{uuid.uuid4().hex}")
    if failures:
        raise RuntimeError(f"PDF retrieval failed ({failures[0]}); no triad score was assigned.")
    if not queries:
        raise ValueError("The application did not invoke PDF retrieval; this case cannot be scored as RAG.")
    answer = result.response
    if not isinstance(answer, str) or not answer.strip() or answer.strip().lower().startswith("agent stopped due to"):
        raise ValueError("The application agent did not produce an answer.")
    return answer, captured, queries


def summarize(run):
    done = [case for case in run["cases"] if case.get("status") == "ok"]
    run["completed"] = len(done)
    run["errors"] = sum(case.get("status") == "error" for case in run["cases"])
    run["pending"] = run["limit"] - run["completed"] - run["errors"]
    run["complete_all_questions"] = len(done) == run["limit"]
    for metric in METRICS:
        values = [case[metric] for case in run["cases"] if case.get(metric) is not None]
        run[f"average_{metric}"] = statistics.mean(values) if values else None
        run[f"{metric}_scored_cases"] = len(values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None, help="Number of questions (default 10)")
    parser.add_argument("--delay", type=float, default=15, help="Seconds between cases (default 15)")
    parser.add_argument("--judge-delay", type=float, default=15, help="Seconds between Groq judge requests (default 15)")
    parser.add_argument("--resume", help="Resume an incomplete pipeline run ID")
    args = parser.parse_args()
    if args.delay < 0 or args.judge_delay < 0:
        parser.error("--delay must not be negative")
    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"]
    env = dotenv_values(ROOT / "evals" / ".env")
    api_key = os.getenv("EVAL_GROQ_API_KEY") or env.get("EVAL_GROQ_API_KEY")
    judge_model = os.getenv("EVAL_GROQ_MODEL") or env.get("EVAL_GROQ_MODEL") or "openai/gpt-oss-20b"
    if not api_key or api_key == "replace_with_your_groq_api_key":
        print("Set EVAL_GROQ_API_KEY in evals/.env.", file=sys.stderr)
        return 1
    history = load_history(REPORTS)
    # Only question inputs are used: the fixed golden contexts are never passed
    # to the application or judge during this end-to-end RAG experiment.
    questions = [{"id": case["id"], "question": case["question"]} for case in cases]
    digest = hashlib.sha256(json.dumps(questions, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    if args.resume:
        run = history.get(f"{args.resume}.json")
        if not isinstance(run, dict) or run.get("evaluation_type") != "rag_pipeline_deepeval" or run.get("questions_sha256") != digest or run.get("judge_model") != judge_model:
            print("Cannot resume: run, questions, or judge model does not match.", file=sys.stderr)
            return 1
        if args.limit is not None and args.limit != run["limit"]:
            parser.error("--limit must match the saved run")
        if run.get("complete_all_questions"):
            print("This run is already complete.")
            return 0
        run.pop("setup_error", None)
    else:
        limit = args.limit if args.limit is not None else len(questions)
        if not 1 <= limit <= len(questions):
            parser.error(f"--limit must be between 1 and {len(questions)}")
        numbers = [int(match.group(1)) for name in history if (match := re.fullmatch(r"run_(\d+)\.json", name))]
        run = {"run": f"run_{max(numbers, default=0) + 1:03d}", "evaluation_type": "rag_pipeline_deepeval", "strategy": "application PDF RAG + DeepEval", "created_utc": datetime.now(timezone.utc).isoformat(), "limit": limit, "judge_provider": "groq", "judge_model": judge_model, "questions_sha256": digest, "metrics_definition": "DeepEval 4.1.5 built-in ContextualRelevancyMetric, FaithfulnessMetric and AnswerRelevancyMetric, adapted from temp/rag-eval-deepeval/evals/eval_rag_pipeline.py. Threshold 0.7. Scores from custom evaluations are not directly comparable. Empty retrieval context is not scored for context relevance or faithfulness.", "data_note": "Live application retrieval, prompt and model; chat history and MLflow writes are disabled for evaluation. No golden context is supplied. Qdrant, database schema and Cloudinary listing are accessed by the production agent.", "cases": []}
        summarize(run)
        generate_report(REPORTS, new_run=run)
    print(f"\n{run['run']} | {run['limit']} questions | actual application PDF RAG | judge {judge_model}", flush=True)
    try:
        from backend.prompts.system_prompt import SYSTEM_PROMPT
        from backend.services.llm_service import get_llm
        llm = get_llm()
        model = getattr(llm, "model_name", None) or str(getattr(llm, "model", "unknown"))
        prompt_hash = hashlib.sha256(SYSTEM_PROMPT.encode("utf-8")).hexdigest()
        if args.resume and run.get("cases") and (run.get("generator_prompt_sha256") != prompt_hash or run.get("generator_model") != model):
            raise ValueError("Application model or prompt changed; start a new pipeline evaluation.")
        run.update(generator_model=model, generator_prompt_sha256=prompt_hash, generator_temperature=getattr(llm, "temperature", None))
        judge = GroqJudge(api_key, judge_model, delay=args.judge_delay)
        indexed = {case["id"]: case for case in run["cases"]}
        for index, case in enumerate(questions[:run["limit"]], 1):
            if indexed.get(case["id"], {}).get("status") == "ok":
                continue
            entry = indexed.get(case["id"], {"id": case["id"], "question": case["question"]})
            if case["id"] not in indexed:
                run["cases"].append(entry)
                indexed[case["id"]] = entry
            entry["status"] = "pending"
            entry.pop("error", None)
            print(f"[{index}/{run['limit']}] {case['id']} - running RAG and judging...", flush=True)
            stop = False
            try:
                if not entry.get("actual_answer"):
                    start = time.perf_counter()
                    answer, retrieved, queries = run_pipeline(case["question"])
                    entry.update(actual_answer=answer, retrieved=retrieved, retrieval_queries=queries, pipeline_seconds=round(time.perf_counter() - start, 3))
                    summarize(run)
                    generate_report(REPORTS, new_run=run, update_run=True)
                context = [chunk["text"] for chunk in entry["retrieved"]]
                test_case = build_test_case(case["question"], entry["actual_answer"], context)
                entry.setdefault("metric_details", {})
                for metric_name, metric in build_metrics(judge).items():
                    if entry["metric_details"].get(metric_name, {}).get("status") in ("ok", "not_applicable"):
                        continue
                    if not context and metric_name in ("context_relevance", "faithfulness"):
                        entry["metric_details"][metric_name] = {"status": "not_applicable", "reason": "No retrieved context."}
                        entry[metric_name] = None
                    else:
                        before = judge.calls
                        try:
                            value = metric.measure(test_case, _show_indicator=False, _log_metric_to_confident=False)
                            if not isinstance(value, (int, float)) or not 0 <= value <= 1:
                                raise ValueError("DeepEval returned an invalid score")
                            entry[metric_name] = float(value)
                            entry["metric_details"][metric_name] = {"status": "ok", "score": float(value), "reason": metric.reason, "success": bool(metric.success)}
                        finally:
                            run["judge_calls"] = run.get("judge_calls", 0) + judge.calls - before
                    summarize(run)
                    generate_report(REPORTS, new_run=run, update_run=True)
                entry["status"] = "ok"
                show = lambda value: f"{value:.1%}" if value is not None else "N/A"
                print(f"[{index}/{run['limit']}] Context: {show(entry.get('context_relevance'))} | Faithfulness: {show(entry.get('faithfulness'))} | Answer relevance: {show(entry.get('answer_relevance'))}", flush=True)
            except Exception as exc:
                entry.update(status="error", error=f"{type(exc).__name__}: {exc}")
                print(f"[{index}/{run['limit']}] ERROR: {type(exc).__name__} (see HTML report)", flush=True)
                stop = isinstance(exc, (JudgeAccessError, JudgeRateLimitError)) or getattr(exc, "status_code", None) in (401, 403, 429)
            summarize(run)
            generate_report(REPORTS, new_run=run, update_run=True)
            if stop:
                print(f"Stopped on an access or quota error. Resume later with --resume {run['run']}.", file=sys.stderr)
                break
            if index < run["limit"] and args.delay:
                time.sleep(args.delay)
    except Exception as exc:
        run["setup_error"] = f"{type(exc).__name__}: {exc}"
        print(f"Setup failed: {type(exc).__name__}: {exc}", file=sys.stderr)
    finally:
        summarize(run)
        generate_report(REPORTS, new_run=run, update_run=True)
        print(f"\nCompleted: {run['completed']}/{run['limit']} | Errors: {run['errors']} | Pending: {run['pending']}")
        for metric in METRICS:
            value = run[f"average_{metric}"]
            print(f"Average {metric.replace('_', ' ')}: {f'{value:.1%}' if value is not None else 'N/A'} ({run[f'{metric}_scored_cases']} scored)")
        print(f"HTML report: {REPORTS / 'index.html'}")
    return 0 if run["complete_all_questions"] and not run.get("setup_error") else 1


if __name__ == "__main__":
    raise SystemExit(main())
