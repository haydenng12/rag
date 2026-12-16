import json
import os
import subprocess
import sys
import tempfile
import unittest


class Commands(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as db:
            def run(*args):
                return subprocess.check_output(
                    [sys.executable, "-m", *args], env=dict(os.environ, RAG_DB=db), text=True)

            result = json.loads(run("scripts.build_embeddings", "demo", "examples"))
            self.assertEqual(result["documents"], 2)
            hit, = json.loads(run("src", "ask", "demo", "INV-42", "--where", "currency=USD",
                                  "--provider", "extractive"))["sources"]
            self.assertEqual(hit["metadata"]["total"], "1200.50")
            run("scripts.cleanup", "demo", "--confirm", "demo")
            self.assertEqual(os.listdir(db), [])
