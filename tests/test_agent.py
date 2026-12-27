import unittest

from research_scout.agent import ResearchAgent, rank_work, validate_queries, validate_refinement
from research_scout.report import format_report


class FakeModel:
    def __init__(self):
        self.json_responses = [
            {"queries": [" urban pothole detection computer vision ", "pothole detection", "x" * 181, 7]},
            {"search_more": True, "query": "pothole detection sensor datasets", "reason": "Need a dataset perspective."},
        ]
        self.prompts = []

    def chat_json(self, prompt):
        self.prompts.append(prompt)
        return self.json_responses.pop(0)

    def chat(self, prompt):
        self.prompts.append(prompt)
        return "Studies report varied detection results [S1]."


class AgentTests(unittest.TestCase):
    def test_query_validation_limits_count_and_length(self):
        self.assertEqual(validate_queries({"queries": [" a  query ", "a query", "z" * 181]}, "fallback"), ["a query"])
        self.assertEqual(validate_queries({"queries": []}, "fallback"), ["fallback"])

    def test_refinement_requires_explicit_true_and_bounded_query(self):
        self.assertIsNone(validate_refinement({"search_more": "true", "query": "question"}))
        self.assertIsNone(validate_refinement({"search_more": True, "query": "x" * 181}))
        self.assertEqual(validate_refinement({"search_more": True, "query": "new angle"}), "new angle")

    def test_rank_uses_query_overlap(self):
        relevant = {"title": "Pothole detection with computer vision", "abstract": "urban roads", "year": 2020, "cited_by_count": 2}
        unrelated = {"title": "Marine biology", "abstract": "coral reef", "year": 2026, "cited_by_count": 500}
        self.assertGreater(rank_work(relevant, "computer vision pothole detection urban roads"), rank_work(unrelated, "computer vision pothole detection urban roads"))

    def test_agent_refines_once_deduplicates_and_assigns_citations(self):
        model = FakeModel()
        queries_called = []
        paper = {"id": "https://openalex.org/W1", "title": "Pothole detection using computer vision", "abstract": "Computer vision for road damage.", "year": 2024, "authors": ["A. Researcher"], "doi": "https://doi.org/10/example", "venue": "Road AI", "cited_by_count": 3}

        def search(query, limit):
            queries_called.append(query)
            return [paper]

        result = ResearchAgent(model, search, 5).run("How does computer vision detect potholes?")
        self.assertEqual(len(queries_called), 3)  # two planned searches and one bounded refinement
        self.assertEqual(queries_called[-1], "pothole detection sensor datasets")
        self.assertEqual(len(result["papers"]), 1)
        self.assertEqual(result["papers"][0]["source_id"], "S1")
        self.assertEqual(len(result["queries"]), 3)
        self.assertIn("[S1]", format_report(result))
        self.assertIn("not a systematic review", format_report(result))

    def test_agent_rejects_empty_question(self):
        with self.assertRaises(ValueError):
            ResearchAgent(FakeModel(), lambda *_: [], 1).run("  ")


if __name__ == "__main__":
    unittest.main()
