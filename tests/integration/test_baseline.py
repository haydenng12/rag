import json
import unittest
from pathlib import Path

from evaluation.benchmarks.smoke import evaluate


class Evaluation(unittest.TestCase):
    def test_baseline(self):
        expected = json.loads(Path("evaluation/reports/baseline.json").read_text())
        self.assertEqual(evaluate(), expected)
