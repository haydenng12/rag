import unittest

from evaluation.metrics.ranking import score


class Ranking(unittest.TestCase):
    def test_duplicates(self):
        self.assertEqual(score(["a", "b"], ["x", "a", "a"]),
                         {"recall_at_5": 0.5, "reciprocal_rank": 0.5})

    def test_negative(self):
        self.assertEqual(score([], ["x"]), {"abstained": False})
