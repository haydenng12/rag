import tempfile
import unittest
from pathlib import Path

from src.storage.vector_store import Store


class Isolation(unittest.TestCase):
    def test_reject_paths(self):
        for value in ("", ".", "a/b", "../client", "a\\b", "x" * 65):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Store(Path("."), value)

    def test_index_alias(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            try:
                (root / "alias.sqlite3").symlink_to(root / "private.sqlite3")
            except OSError:
                self.skipTest("Symlink creation unavailable")
            with self.assertRaises(ValueError):
                Store(root, "alias")
