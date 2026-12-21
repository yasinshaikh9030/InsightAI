import unittest
from unittest.mock import patch

from deepeval.metrics import AnswerRelevancyMetric, ContextualRelevancyMetric, FaithfulnessMetric
from evals.pipeline_level.reference_metrics import GroqJudge, build_metrics, build_test_case
from evals.pipeline_level.run import summarize


class PipelineTriadTests(unittest.TestCase):
    def test_reference_metrics_use_configured_groq_judge(self):
        judge = GroqJudge("key", "test-model", delay=0)
        metrics = build_metrics(judge)
        for name, cls in (("context_relevance", ContextualRelevancyMetric), ("faithfulness", FaithfulnessMetric), ("answer_relevance", AnswerRelevancyMetric)):
            self.assertIsInstance(metrics[name], cls)
            self.assertIs(metrics[name].model, judge)
            self.assertEqual(metrics[name].threshold, 0.7)

    def test_test_case_uses_actual_context(self):
        case = build_test_case("question", "answer", ["retrieved"])
        self.assertEqual((case.input, case.actual_output, case.retrieval_context), ("question", "answer", ["retrieved"]))

    def test_summary_shows_scored_denominators(self):
        run = {"limit": 3, "cases": [{"status": "ok", "context_relevance": 0.5, "faithfulness": None, "answer_relevance": 1}, {"status": "error"}]}
        summarize(run)
        self.assertEqual((run["completed"], run["errors"], run["pending"]), (1, 1, 1))
        self.assertEqual(run["average_context_relevance"], 0.5)
        self.assertIsNone(run["average_faithfulness"])
        self.assertEqual(run["faithfulness_scored_cases"], 0)


if __name__ == "__main__":
    unittest.main()
