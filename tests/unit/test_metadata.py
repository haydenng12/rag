import unittest

from src.processing.extraction.metadata import enrich


class Metadata(unittest.TestCase):
    def test_policy(self):
        self.assertEqual(enrich("Policy Number: A-9", {}),
                         {"policy_id": "A-9", "document_type": "policy"})

    def test_override(self):
        result = enrich("Policy ID: old", {"policy_id": "new", "team": "ops"})
        self.assertEqual(result["policy_id"], "new")
        self.assertEqual(result["team"], "ops")

    def test_general(self):
        self.assertEqual(enrich("Overview of benefits", {}), {})
