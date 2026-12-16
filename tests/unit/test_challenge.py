import unittest
from math import log2

from evaluation.metrics.challenge import measure, summarize


class Ranking(unittest.TestCase):
    def test_duplicate_uses_slot_but_only_first_copy_gets_credit(self):
        result = measure([1, 2], [3, 1, 1, 2])
        self.assertEqual(result["reciprocal_rank"], 0.5)
        self.assertAlmostEqual(result["ndcg_at_10"],
                               (1/log2(3) + 1/log2(5)) / (1 + 1/log2(3)))
        self.assertEqual(measure([1, 2], [1, 1])["recall_at_5"], 0.5)

    def test_cutoffs(self):
        ranked = list(range(1, 12))
        result = measure([5, 6, 10, 11], ranked)
        self.assertEqual(result["recall_at_5"], 0.25)
        self.assertEqual(result["recall_at_10"], 0.75)
        late = measure([11], ranked)
        self.assertEqual(late["reciprocal_rank"], 1/11)
        self.assertEqual(late["ndcg_at_10"], 0)

    def test_macro_and_negatives(self):
        cases = [{"expected": e, "metrics": measure(e, r)} for e, r in
                 [([1], []), ([2, 3], [2, 3]), ([], []), ([], [4]), ([], [7])]]
        summary = summarize(cases)
        self.assertEqual(summary["mrr"], 0.5)
        self.assertEqual(summary["recall_at_10"], 0.5)
        self.assertEqual(summary["negative_abstention"], 1/3)
