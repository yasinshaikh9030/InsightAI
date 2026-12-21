"""Compact terminal output for a retrieval evaluation run."""
import os
import sys

COLORS = {"cyan": "36", "green": "32", "yellow": "33", "red": "31", "bold": "1"}


def _enable_color():
    if os.environ.get("NO_COLOR") is not None or not sys.stdout.isatty():
        return False
    if os.name != "nt":
        return True
    try:
        import ctypes
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)
        mode = ctypes.c_uint()
        return bool(kernel.GetConsoleMode(handle, ctypes.byref(mode)) and kernel.SetConsoleMode(handle, mode.value | 0x0004))
    except (AttributeError, OSError):
        return False


COLOR_ENABLED = _enable_color()


def color(text, tone):
    return f"\033[{COLORS[tone]}m{text}\033[0m" if COLOR_ENABLED else str(text)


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
