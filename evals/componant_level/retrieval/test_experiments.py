import unittest
from unittest.mock import Mock, patch

from judge import JudgeRateLimitError, parse_retry_after
from langchain_core.documents import Document
from strategies import retrieve
from run import judge_with_retry, summarize


class ExperimentTests(unittest.TestCase):
    def test_reranker_orders_candidates_and_keeps_original_scores(self):
        db = Mock()
        db.similarity_search_with_score.return_value = [(Document(page_content="first"), 0.9), (Document(page_content="second"), 0.8)]
        reranker = Mock()
        reranker.predict.return_value = [0.2, 0.9]
        rows, elapsed = retrieve(db, "query", 1, "rerank", 2, reranker)
        self.assertEqual(rows[0]["document"].page_content, "second")
        self.assertEqual(rows[0]["original_rank"], 2)
        self.assertEqual(rows[0]["final_rank"], 1)
        self.assertEqual(rows[0]["similarity_score"], 0.8)
        self.assertGreaterEqual(elapsed, 0)

    def test_summarize_excludes_failed_cases(self):
        run = {"limit": 3, "cases": [{"status": "ok", "evidence_hit": True, "precision_at_k": 0.4, "claim_recall_at_k": 1}, {"status": "error"}]}
        summarize(run)
        self.assertEqual((run["completed"], run["errors"], run["pending"]), (1, 1, 1))
        self.assertEqual(run["average_precision_at_k"], 0.4)
        self.assertFalse(run["complete_all_questions"])

    def test_retry_respects_rate_limit_and_stops_for_long_wait(self):
        self.assertEqual(parse_retry_after("12"), 12)
        args = Mock(k=5, judge_model="test", judge_timeout=10, max_retries=1, max_retry_wait=30)
        entry = {}
        with patch("run.judge_retrieval", side_effect=[JudgeRateLimitError(2), {"precision_at_k": 1}]), patch("run.time.sleep") as sleep:
            result = judge_with_retry({"question": "q", "ideal_answer": "a"}, [], args, "key", entry)
        self.assertEqual(result["precision_at_k"], 1)
        self.assertEqual(entry["judge_attempts"], 2)
        sleep.assert_called_once_with(2)
        with patch("run.judge_retrieval", side_effect=JudgeRateLimitError(3600)), patch("run.time.sleep") as sleep:
            with self.assertRaises(JudgeRateLimitError):
                judge_with_retry({"question": "q", "ideal_answer": "a"}, [], args, "key", {})
        sleep.assert_not_called()
