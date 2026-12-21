"""Generate a self-contained, local HTML dashboard from evaluation reports."""
import argparse
import html
import json
import re
import os
import tempfile
from pathlib import Path

REPORT_DIR = Path(__file__).resolve().parent / "eval_report"


def esc(value):
    return html.escape(str(value), quote=True)


def display(value):
    if isinstance(value, (dict, list)):
        return f"<pre>{esc(json.dumps(value, ensure_ascii=False, indent=2))}</pre>"
    if value is None:
        return "<span class='muted'>Not available</span>"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    return esc(value)


def label(name):
    return esc(str(name).replace("_", " ").capitalize())


def render_run(path, data):
    if not isinstance(data, dict):
        return f"<section class='card'><h2>{esc(path.name)}</h2>{display(data)}</section>"
    title = data.get("run", path.stem)
    cases = data.get("cases")
    summary = [(key, value) for key, value in data.items() if key != "cases"]
    fields = "".join(f"<div class='field'><dt>{label(key)}</dt><dd>{display(value)}</dd></div>" for key, value in summary)
    case_html = ""
    if isinstance(cases, list):
        cards = []
        for index, case in enumerate(cases, 1):
            if not isinstance(case, dict):
                cards.append(f"<article class='case'>{display(case)}</article>")
                continue
            heading = case.get("question") or case.get("input") or case.get("id") or f"Case {index}"
            status = "Error" if case.get("status") == "error" else "Evidence found" if case.get("evidence_hit") is True else "Evidence not found" if case.get("evidence_hit") is False else str(case.get("status", "Recorded"))
            details = "".join(f"<div class='field'><dt>{label(key)}</dt><dd>{display(value)}</dd></div>" for key, value in case.items() if key not in ("question", "input"))
            cards.append(f"<details class='case'><summary><span>{esc(heading)}</span><span class='badge'>{esc(status)}</span></summary><dl>{details}</dl></details>")
        case_html = f"<h3>Cases ({len(cases)})</h3>" + "".join(cards)
    elif cases is not None:
        case_html = f"<h3>Cases</h3>{display(cases)}"
    return f"<section class='card'><h2>{esc(title)}</h2><p class='muted'>{esc(path.name)}</p><dl>{fields}</dl>{case_html}</section>"


def load_history(directory=REPORT_DIR):
    """Load embedded run data and import existing legacy JSON files once."""
    directory = Path(directory)
    records = {}
    index = directory / "index.html"
    if index.exists():
        contents = index.read_text(encoding="utf-8")
        match = re.search(r'<script type="application/json" id="evaluation-history">(.*?)</script>', contents, re.DOTALL)
        if match:
            embedded = json.loads(match.group(1))
            if not isinstance(embedded, dict):
                raise ValueError("Existing HTML report history is invalid; preserving it unchanged.")
            records.update(embedded)
    for path in sorted(directory.rglob("*.json")):
        name = str(path.relative_to(directory))
        if name not in records:
            records[name] = json.loads(path.read_text(encoding="utf-8"))
    return records


def generate_report(directory=REPORT_DIR, new_run=None, update_run=False):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    history = load_history(directory)
    if new_run is not None:
        name = new_run.get("run")
        if not isinstance(name, str) or not re.fullmatch(r"run_\d+", name):
            raise ValueError("New evaluation runs must have a run_NNN identifier.")
        key = f"{name}.json"
        if key in history and not update_run:
            raise ValueError(f"Run {name} already exists; refusing to overwrite its results.")
        if update_run and key not in history:
            raise ValueError(f"Run {name} not found; cannot update its results.")
        history[key] = new_run
    sections = [render_run(Path(name), data) for name, data in sorted(history.items(), reverse=True)]
    json_stems = {directory / Path(name).with_suffix("") for name in history}
    for path in sorted(directory.rglob("*.txt"), key=lambda p: str(p).casefold()):
        if path.with_suffix("") in json_stems:
            continue
        try:
            sections.append(f"<section class='card'><h2>{esc(path.relative_to(directory))}</h2><pre>{esc(path.read_text(encoding='utf-8'))}</pre></section>")
        except (OSError, UnicodeError) as exc:
            sections.append(f"<section class='card'><h2>{esc(path.name)}</h2><p>Could not read report: {esc(exc)}</p></section>")
    runs = [value for value in history.values() if isinstance(value, dict) and value.get("run")]
    comparison = ""
    if runs:
        rows = "".join(f"<tr><td>{esc(run.get('run'))}</td><td>{display(run.get('strategy', 'legacy'))}</td><td>{display(run.get('judge_model'))}</td><td>{display(run.get('k'))}</td><td>{display(run.get('completed'))}/{display(run.get('limit'))}</td><td>{display(run.get('average_precision_at_k'))}</td><td>{display(run.get('average_claim_recall_at_k'))}</td><td>{display(run.get('average_context_relevance'))}</td><td>{display(run.get('average_faithfulness'))}</td><td>{display(run.get('average_answer_relevance'))}</td></tr>" for run in reversed(runs))
        comparison = "<section class='card'><h2>Run comparison</h2><p class='muted'>Only compare complete runs of the same evaluation type, questions, settings, judge, and corpus. Corpus snapshots are not yet captured automatically.</p><div style='overflow:auto'><table><thead><tr><th>Run</th><th>Strategy</th><th>Judge</th><th>k</th><th>Completed</th><th>Precision</th><th>Claim recall</th><th>Context relevance</th><th>Faithfulness</th><th>Answer relevance</th></tr></thead><tbody>" + rows + "</tbody></table></div></section>"
    content = comparison + ("".join(sections) or "<section class='card'><h2>No reports yet</h2><p>Run an evaluation and generate this page again.</p></section>")
    page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>InsightAI evaluation reports</title><style>
    *{box-sizing:border-box}body{margin:0;background:#faf9f7;color:#202026;font:15px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}main{max-width:1100px;margin:auto;padding:36px 20px 72px}h1{font-size:clamp(26px,5vw,38px);margin:0}h2{margin:0;font-size:22px}h3{margin:28px 0 12px}.eyebrow{color:#e56300;font-size:12px;font-weight:750;letter-spacing:.12em;text-transform:uppercase}.muted{color:#71717d}.card{background:white;border:1px solid #ebe8e4;border-radius:18px;padding:24px;margin-top:20px;box-shadow:0 6px 25px #30201008}.field{padding:10px 0;border-bottom:1px solid #f1efec}dt{font-size:12px;font-weight:700;color:#777582;text-transform:uppercase;letter-spacing:.04em}dd{margin:4px 0 0;overflow-wrap:anywhere}.case{border:1px solid #eeeae5;border-radius:12px;margin:8px 0;padding:12px 14px}.case summary{cursor:pointer;display:flex;justify-content:space-between;gap:12px;font-weight:650}.badge{background:#fff2e9;color:#a64700;border-radius:999px;padding:3px 9px;font-size:11px;white-space:nowrap;height:max-content}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f8f7f5;border-radius:10px;padding:12px;font-size:12px;max-height:400px;overflow:auto}@media(max-width:600px){main{padding:24px 14px}.card{padding:18px}.case summary{flex-direction:column}}
    table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:10px;border-bottom:1px solid #eee;white-space:nowrap}
    </style></head><body><main><div class="eyebrow">InsightAI · Evaluation</div><h1>Evaluation reports</h1><p class="muted">Run summaries and per-question details. Open a question to inspect its recorded fields.</p>""" + content + "</main><script type=\"application/json\" id=\"evaluation-history\">" + json.dumps(history, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026") + "</script></body></html>"
    output = directory / "index.html"
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory, prefix=".report-", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(page)
        os.replace(temporary, output)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports-dir", type=Path, default=REPORT_DIR)
    print(f"HTML report saved: {generate_report(parser.parse_args().reports_dir)}")
