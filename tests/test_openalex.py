import unittest

from research_scout.openalex import normalize_work, reconstruct_abstract


class OpenAlexTests(unittest.TestCase):
    def test_reconstruct_abstract_orders_tokens_by_position(self):
        index = {"roads": [2], "Safe": [0], "are": [1, 3]}
        self.assertEqual(reconstruct_abstract(index), "Safe are roads are")

    def test_missing_abstract_is_empty(self):
        self.assertEqual(reconstruct_abstract(None), "")

    def test_normalize_work_handles_missing_metadata(self):
        work = normalize_work({"id": "W1", "authorships": [], "cited_by_count": None})
        self.assertEqual(work["title"], "Untitled work")
        self.assertEqual(work["abstract"], "")
        self.assertEqual(work["authors"], [])
        self.assertEqual(work["cited_by_count"], 0)


if __name__ == "__main__":
    unittest.main()
