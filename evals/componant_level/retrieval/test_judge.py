import io
import json
import unittest
from unittest.mock import patch

from langchain_core.documents import Document
from judge import evaluate


class JudgeTests(unittest.TestCase):
    def test_scores_top_k_and_atomic_claims(self):
        content = {"chunk_judgments": [{"index": 0, "relevant": True, "reason": "Answers question"}, {"index": 1, "relevant": False, "reason": "Unrelated"}], "claim_judgments": [{"claim": "first", "supported": True, "reason": "Present"}, {"claim": "second", "supported": False, "reason": "Missing"}]}
        response = json.dumps({"choices": [{"message": {"content": json.dumps(content)}}]}).encode()
        with patch("judge.urlopen", return_value=io.BytesIO(response)) as mock_urlopen:
            result = evaluate("question", "first and second", [Document(page_content="first"), Document(page_content="other")], 5, api_key="test-key")
        self.assertEqual(mock_urlopen.call_args.args[0].full_url, "https://api.groq.com/openai/v1/chat/completions")
        self.assertEqual(mock_urlopen.call_args.args[0].get_header("User-agent"), "Mozilla/5.0")
        self.assertEqual(result["precision_at_k"], 0.2)
        self.assertEqual(result["claim_recall_at_k"], 0.5)

    def test_rejects_missing_key(self):
        with self.assertRaises(ValueError):
            evaluate("question", "claim", [], 5, api_key="")

    def test_no_chunks_has_zero_scores(self):
        content = {"chunk_judgments": [], "claim_judgments": [{"claim": "claim", "supported": False, "reason": "No chunks"}]}
        response = json.dumps({"choices": [{"message": {"content": json.dumps(content)}}]}).encode()
        with patch("judge.urlopen", return_value=io.BytesIO(response)):
            result = evaluate("question", "claim", [], 5, api_key="test-key")
        self.assertEqual(result["precision_at_k"], 0)
        self.assertEqual(result["claim_recall_at_k"], 0)

    def test_missing_verdict_is_error_not_zero(self):
        response = json.dumps({"choices": [{"message": {"content": json.dumps({"chunk_judgments": [], "claim_judgments": []})}}]}).encode()
        with patch("judge.urlopen", return_value=io.BytesIO(response)), self.assertRaises(ValueError):
            evaluate("question", "claim", [Document(page_content="text")], 1, api_key="test-key")


if __name__ == "__main__":
    unittest.main()
