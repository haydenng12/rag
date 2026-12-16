import json
import unittest
from pathlib import Path

from evaluation.benchmarks.challenge import evaluate, load_split


class Challenge(unittest.TestCase):
    def test_group_separation_and_labels(self):
        seen_names, seen_records, seen_questions = set(), set(), set()
        for split in ("development", "heldout"):
            _, groups = load_split(split)
            questions = set()
            self.assertEqual(len(groups), 2)
            for group in groups:
                name, records = group["workspace"], group["records"]
                self.assertNotIn(name, seen_names)
                seen_names.add(name)
                self.assertEqual(len(records), 20)
                self.assertEqual(len(set(records)), 19)
                self.assertFalse(seen_records.intersection(records))
                seen_records.update(records)
                self.assertEqual(len({c["tag"] for c in group["cases"]}), 16)
                for case in group["cases"]:
                    questions.add(case["question"])
                    expected = case["expected"]
                    self.assertEqual(len(expected), len(set(expected)))
                    for key in expected:
                        self.assertEqual(records.index(records[key]), key)
            self.assertFalse(seen_questions.intersection(questions))
            seen_questions.update(questions)

    def test_development_replay(self):
        report = evaluate("development")
        baseline = Path("evaluation/reports/development.json")
        self.assertEqual(report, json.loads(baseline.read_text()))
        for case in report["cases"]:
            if case["tag"] == "foreign":
                self.assertEqual(case["ranked"], [])
