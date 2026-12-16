import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.check_context import check


class Context(unittest.TestCase):
    def test_contracts(self):
        self.assertEqual(check(Path.cwd()), [])

    def test_missing_input(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree("workflow", root / "workflow")
            shutil.copy("CONTEXT.md", root)
            (root / "docs").mkdir()
            shutil.copy("docs/MODULES.md", root / "docs")
            (root / "evaluation").mkdir()
            shutil.copy("evaluation/README.md", root / "evaluation")
            self.assertEqual(check(root), [])
            (root / "workflow/02_implement/output/structure-001.md").unlink()
            self.assertTrue(any("Missing upstream" in error for error in check(root)))
