import json
import tempfile
import unittest
from pathlib import Path

from evals.report_html import generate_report, load_history


class ReportTests(unittest.TestCase):
    def test_history_is_preserved_in_one_html_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            legacy = {"run": "run_001", "cases": [{"question": "Earlier"}]}
            (path / "run_001.json").write_text(json.dumps(legacy), encoding="utf-8")
            generate_report(path, {"run": "run_002", "cases": [{"question": "</script><script>alert(1)</script>"}]})
            generate_report(path, {"run": "run_003", "cases": []})
            history = load_history(path)
            self.assertEqual(set(history), {"run_001.json", "run_002.json", "run_003.json"})
            page = (path / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("</script><script>alert(1)</script>", page)
            self.assertFalse((path / "run_002.json").exists())
            self.assertFalse((path / "run_003.txt").exists())

    def test_duplicate_run_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            generate_report(tmp, {"run": "run_001"})
            with self.assertRaises(ValueError):
                generate_report(tmp, {"run": "run_001"})

    def test_checkpoint_updates_existing_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            generate_report(tmp, {"run": "run_001", "completed": 0})
            generate_report(tmp, {"run": "run_001", "completed": 1}, update_run=True)
            self.assertEqual(load_history(tmp)["run_001.json"]["completed"], 1)
