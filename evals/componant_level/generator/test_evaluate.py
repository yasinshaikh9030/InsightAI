import unittest
from unittest.mock import patch

from evals.componant_level.generator.evaluate import generate, score, summarize, validate


class GeneratorTests(unittest.TestCase):
    def test_separate_faithfulness_and_relevance(self):
        judgments = {"abstained": False, "statements": [
            {"claim": "Revenue was 10", "factual": True, "supported": True, "relevant": True, "reason": "Supported"},
            {"claim": "There were 5 stores", "factual": True, "supported": False, "relevant": False, "reason": "Not in context"},
        ]}
        with patch("evals.componant_level.generator.evaluate.judge_json", return_value=judgments):
            result = score("What is revenue?", ["Revenue was 10"], "Revenue was 10 and there were 5 stores", "key", "model")
        self.assertEqual(result["faithfulness"], 0.5)
        self.assertEqual(result["answer_relevance"], 0.5)

    def test_abstention_is_not_a_perfect_score(self):
        with patch("evals.componant_level.generator.evaluate.judge_json", return_value={"abstained": True, "statements": []}):
            result = score("question", ["unrelated"], "I do not know", "key", "model")
        self.assertIsNone(result["faithfulness"])
        self.assertIsNone(result["answer_relevance"])
        self.assertTrue(result["abstained"])

    def test_invalid_judgment_is_error(self):
        with patch("evals.componant_level.generator.evaluate.judge_json", return_value={"abstained": False, "statements": [{"claim": "x", "factual": True, "supported": "yes", "relevant": True, "reason": "x"}]}):
            with self.assertRaises(ValueError):
                score("q", ["context"], "answer", "key", "model")

    def test_fixed_tool_uses_application_prompt(self):
        captured = {}

        def create_agent(llm, tools, prompt):
            captured["prompt"] = prompt
            return "fake-agent"

        class FakeExecutor:
            def __init__(self, agent, tools, **kwargs):
                self.tool = tools[0]

            def invoke(self, inputs):
                captured["context"] = self.tool.invoke({"query": inputs["input"]})
                return {"output": "Grounded answer"}

        with patch("langchain_classic.agents.create_tool_calling_agent", side_effect=create_agent), patch("langchain_classic.agents.AgentExecutor", FakeExecutor):
            answer, calls = generate("What is revenue?", ["Revenue is 10"], "report.pdf", 4, object())
        self.assertEqual((answer, calls), ("Grounded answer", 1))
        self.assertIn("Revenue is 10", captured["context"])
        self.assertIn("report.pdf", captured["context"])
        self.assertIn("You are InsightAI", captured["prompt"].messages[0].content)
        self.assertIn("Give recommendations only when requested", captured["prompt"].messages[0].content)

    def test_agent_iteration_limit_is_an_error(self):
        class StoppedExecutor:
            def __init__(self, agent, tools, **kwargs):
                self.tool = tools[0]

            def invoke(self, inputs):
                self.tool.invoke({"query": inputs["input"]})
                return {"output": "Agent stopped due to max iterations."}

        with patch("langchain_classic.agents.create_tool_calling_agent", return_value="agent"), patch("langchain_classic.agents.AgentExecutor", StoppedExecutor):
            with self.assertRaisesRegex(ValueError, "did not produce an answer"):
                generate("question", ["context"], "report.pdf", 4, object())

    def test_summary_excludes_unscored_values(self):
        run = {"limit": 2, "cases": [{"status": "ok", "faithfulness": None, "answer_relevance": None}, {"status": "ok", "faithfulness": 0.5, "answer_relevance": 1}]}
        summarize(run)
        self.assertEqual(run["average_faithfulness"], 0.5)
        self.assertEqual(run["faithfulness_scored_cases"], 1)


if __name__ == "__main__":
    unittest.main()
