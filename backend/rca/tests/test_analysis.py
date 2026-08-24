import unittest
from unittest.mock import patch
import os
import pandas as pd
from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.rca.agent import analyze
from backend.rca.routes import router
from backend.rca.web_research import build_recommendations


def sample_data():
    return pd.DataFrame({
        "date": ["2026-06-10", "2026-06-10", "2026-07-10", "2026-07-10"],
        "product": ["A", "B", "A", "B"], "region": ["West"] * 4,
        "sales": [1000, 500, 500, 450], "inventory": [100, 80, 50, 80], "price": [10, 10, 10, 10],
    })


class RCAAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.research_env = patch.dict(os.environ, {"RCA_ENABLE_WEB_RESEARCH": "false"})
        self.research_env.start()

    def tearDown(self):
        self.research_env.stop()
    def test_rca_uses_actual_contribution_and_driver_data(self):
        result = analyze(sample_data(), "Why did sales decrease in July?")
        self.assertEqual(result["performance_change"]["absolute_change"], -550)
        product_a = next(item for item in result["evidence"] if item["entity"] == "A" and item["dimension"] == "product")
        self.assertGreater(product_a["contribution_to_decline"], 90)
        self.assertTrue(any(driver["driver"] == "inventory" for driver in product_a["drivers"]))


    def test_rca_without_date_returns_data_summary(self):
        data = sample_data().drop(columns="date")
        result = analyze(data, "Why did sales decrease?")
        self.assertEqual(result["performance_change"]["direction"], "information")
        self.assertIn("no usable date", result["analysis_notes"][0])

    def test_question_scope_changes_the_numerical_result(self):
        data = pd.DataFrame({
            "date": ["2026-06-10", "2026-07-10"] * 2,
            "product": ["Product Alpha", "Product Alpha", "Product Beta", "Product Beta"],
            "region": ["North"] * 4, "sales": [1000, 400, 500, 600], "inventory": [100, 40, 50, 60],
        })
        scoped = analyze(data, "Why did sales decrease for Product Alpha in July versus June?")
        all_products = analyze(data, "Why did sales decrease in July versus June?")
        self.assertEqual(scoped["analysis_scope"], "product: Product Alpha")
        self.assertEqual(scoped["performance_change"]["absolute_change"], -600)
        self.assertEqual(all_products["performance_change"]["absolute_change"], -500)
        self.assertTrue(any(cause["title"] == "Selected product: Product Alpha" for cause in scoped["root_causes"]))

    def test_open_ended_and_ranking_questions_return_data_not_rejection(self):
        open_ended = analyze(sample_data(), "Can you help me understand this dataset?")
        ranked = analyze(sample_data(), "Which product has the highest sales?")
        self.assertIn(open_ended["performance_change"]["metric"], {"sales", "quantity", "inventory", "price"})
        self.assertEqual(ranked["performance_change"]["direction"], "ranking")
        self.assertGreater(len(ranked["root_causes"]), 0)

    def test_unavailable_period_returns_a_data_availability_answer(self):
        result = analyze(sample_data(), "Why did sales decrease in December?")
        self.assertEqual(result["performance_change"]["direction"], "information")
        self.assertEqual(result["performance_change"]["comparison"], "Requested period unavailable")

    def test_price_ranking_uses_average_not_sum_and_is_not_labeled_root_cause(self):
        data = pd.DataFrame({"date": ["2026-06-01"] * 4, "city": ["A", "A", "B", "B"], "unit_price": [100, 1, 60, 60], "sales": [1, 1, 1, 1]})
        result = analyze(data, "Which city has the highest average unit price?")
        self.assertEqual(result["result_type"], "descriptive")
        self.assertEqual(result["root_causes"][0]["title"], "#1 B")
        self.assertEqual(result["root_causes"][0]["evidence"][0]["value"], 60)

    @patch("backend.rca.web_research.search_public_guidance")
    def test_recommendations_include_public_guidance_links(self, mock_search):
        mock_search.return_value = [{"title": "Inventory guidance", "url": "https://example.com/inventory"}]
        recommendations = build_recommendations("Why did sales decline?", {"performance_change": {"metric": "sales"}, "root_causes": [{"possible_cause": "Inventory decreased by 20%."}]})
        self.assertIn("replenishment", recommendations[0]["action"])
        self.assertEqual(recommendations[0]["sources"][0]["url"], "https://example.com/inventory")

    def test_rca_api_integration_with_dataset_adapter(self):
        app = FastAPI()
        app.include_router(router)
        with patch("backend.rca.routes.load_dataset", return_value=sample_data()):
            response = TestClient(app).post("/api/rca/analyze", json={
                "dataset_id": "demo_sales", "question": "Why did sales decrease in July?"
            })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["performance_change"]["absolute_change"], -550)
