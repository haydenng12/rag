import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.inference.inference_engine import ask
from src.verification.response_parser import parse
from src.processing.chunking.windows import chunks
from src.domains.accounting.extractor import extract
from src.domains.accounting.validator import metadata
from src.rag.indexing.indexer import index
from src.storage.vector_store import Store


class Pipeline(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.store = Store(self.root, "demo")
        self.config = dict(provider="extractive", embedding="sparse")
        index(Path("examples"), self.store, self.config)

    def search(self, question, **filters):
        return ask(self.store, self.config, question, filters)["sources"]

    def test_invoice(self):
        hit, = self.search("INV-42 due date", tax_year=2026, currency="usd")
        self.assertEqual(hit["location"], "CSV row 2")
        self.assertEqual(hit["metadata"]["total"], "1200.50")
        self.assertFalse(self.search("INV-42 due date", currency="CAD"))
        self.assertFalse(self.search("INV-999 due date"))

    def test_insurance(self):
        hit, = self.search("coverage", policy_id="p-11")
        self.assertIn("flood", hit["text"])

    def test_workspace(self):
        other = Store(self.root, "other")
        (self.root / "notes.txt").write_text("internal memo")
        index(self.root, other, self.config)
        self.assertFalse(self.search("internal"))
        self.assertFalse(ask(other, self.config, "coverage", {})["sources"])
        with self.assertRaises(ValueError):
            Store(self.root, "../other")

    def test_replacement(self):
        (self.root / "guide.txt").write_text("parking instructions")
        side = self.root / "guide.txt.json"
        side.write_text('{"due_date":"invalid"}')
        with self.assertRaises(ValueError):
            index(self.root, self.store, self.config)
        self.assertTrue(self.search("coverage"))
        side.unlink()
        index(self.root, self.store, self.config)
        self.assertFalse(self.search("coverage"))
        self.assertTrue(self.search("parking"))

    def test_windows(self):
        self.assertEqual(list(chunks("a b c d e", 3, 1)), ["a b c", "c d e"])

    def test_metadata(self):
        self.assertEqual(extract("Total: $1,005.02\nTax: -3.40"),
                         {"total": "1005.02", "tax": "-3.40"})
        with self.assertRaises(ValueError):
            metadata({"total": 1.04})

    def test_model_change(self):
        self.config["embedding"] = "new"
        with self.assertRaises(ValueError):
            self.search("coverage")

    @patch("httpx.post")
    def test_semantic(self, post):
        self.config.update(embedding="mock", ollama_url="http://localhost")
        post.return_value.json.side_effect = [
            {"embeddings": [[0, 1], [0, 1], [1, 0]]}, {"embeddings": [[1, 0]]}]
        index(Path("examples"), self.store, self.config)
        hit, = self.search("water")
        self.assertEqual(hit["source"], "policy.md")

    @patch("httpx.post")
    def test_generation(self, post):
        self.config.update(provider="local", models={"local": "test"},
                           max_tokens=100, ollama_url="http://localhost")
        post.return_value.json.return_value = {
            "response": json.dumps({"answer": "June 1", "citations": [1]})}
        hit, = self.search("INV-42", currency="USD")
        self.assertEqual(hit["id"], 1)
        self.assertNotIn("Maple", post.call_args.kwargs["json"]["prompt"])
        self.assertFalse(self.search("unrelated"))
        post.assert_called_once()

    def test_bad_citation(self):
        for invalid in [0, 2, True, "1"]:
            with self.assertRaises(ValueError):
                parse(json.dumps({"answer": "x", "citations": [invalid]}), [{}])

    def test_office(self):
        from openpyxl import Workbook
        from docx import Document
        book = Workbook()
        book.active.append(["Vendor", "Total"])
        book.active.append(["Pine", "3.45"])
        book.save(self.root / "sheet.xlsx")
        doc = Document()
        doc.add_paragraph("Travel reimbursement")
        doc.save(self.root / "guide.docx")
        index(self.root, self.store, self.config)
        self.assertEqual(self.search("Pine")[0]["location"], "Sheet row 2")
        self.assertEqual(self.search("travel")[0]["source"], "guide.docx")

    def test_blank_pdf(self):
        from pypdf import PdfWriter
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.write(self.root / "empty.pdf")
        with self.assertRaisesRegex(ValueError, "OCR"):
            index(self.root, self.store, self.config)
        self.assertTrue(self.search("coverage"))

    def test_multiple_invoices(self):
        hits = self.search("Compare INV-42 and INV-43")
        self.assertEqual({h["metadata"]["invoice_number"] for h in hits}, {"INV-42", "INV-43"})

    def test_pdf_location(self):
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
        writer = PdfWriter()
        for label in ["Introduction", "Vendor: Alder"]:
            page = writer.add_blank_page(width=300, height=300)
            font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                     NameObject("/Subtype"): NameObject("/Type1"),
                                     NameObject("/BaseFont"): NameObject("/Helvetica")})
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
            stream = DecodedStreamObject()
            stream.set_data(f"BT /F1 12 Tf 15 150 Td ({label}) Tj ET".encode())
            # PDF streams must be indirect objects for standards-compliant readers.
            page[NameObject("/Contents")] = writer._add_object(stream)
        writer.write(self.root / "statement.pdf")
        index(self.root, self.store, self.config)
        hit, = self.search("Alder", vendor="alder")
        self.assertEqual(hit["location"], "page 2")
