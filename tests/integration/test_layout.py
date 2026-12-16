import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from evaluation.benchmarks.layout import evaluate
from evaluation.datasets.invoice_pdf import ITEMS, SECOND, grid, invoice, text, write_pdf
from src.ingestion.parsers.pdf import inspect_pdf, sections
from src.rag.indexing.indexer import index
from src.rag.retrieval.retriever import retrieve
from src.storage.vector_store import Store


class Layout(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.docs = root / "documents"
        self.docs.mkdir()
        self.path = self.docs / "invoice.pdf"
        self.store = Store(root / "db", "layout")
        self.config = {"embedding": "sparse"}

    def test_benchmark(self):
        report = evaluate()
        self.assertEqual(report["errors"], [])
        counts = report["counts"]
        self.assertEqual(counts["expected_rows"], 5)
        self.assertEqual(counts["extracted_rows"], counts["exact_rows"])
        self.assertEqual(counts["exact_rows"], 5)
        self.assertEqual(counts["header_matches"], 20)
        self.assertEqual(counts["cell_matches"], 20)

    def test_coordinates_and_no_double_index(self):
        invoice(self.path)
        parts = list(sections(self.path))
        self.assertEqual(len(parts), 7)
        self.assertIn("Payment terms", parts[0].text)
        self.assertNotIn("Support", parts[0].text)
        self.assertEqual(parts[1].location, "page 1 table 1 row 2")
        proof = parts[1].provenance
        self.assertEqual(proof["bbox"], [40, 158, 560, 194])
        self.assertEqual(proof["cells"][3]["bbox"], [436, 158, 560, 194])
        self.assertEqual(proof["header_bbox"], [40, 122, 560, 158])
        self.assertEqual(parts[2].text, "Description: Travel credit\nAmount: -15.00")
        self.assertIn("Cloud backup", parts[3].text)

    def test_search_context_and_sidecar(self):
        invoice(self.path)
        self.path.with_suffix(".pdf.json").write_text('{"vendor":"Override"}')
        index(self.docs, self.store, self.config)
        filters = {"invoice_number": "LAB-2", "vendor": "Override"}
        hit, = retrieve(self.store, self.config, "Equipment", filters)
        self.assertEqual(hit["provenance"]["page"], 2)
        self.assertIn("Amount: 3,600.00", hit["text"])
        self.assertEqual(hit["metadata"]["currency"], "USD")
        self.assertFalse(retrieve(self.store, self.config, "Support", filters))

    def test_multiple_tables_and_no_inherited_balance(self):
        write_pdf(self.path, [("\n".join([text(40, 720, "Total: 999.00"),
                                           grid(ITEMS), grid(SECOND, top=450)]), 0)])
        index(self.docs, self.store, self.config)
        hit, = retrieve(self.store, self.config, "Freight", {})
        self.assertEqual(hit["location"], "page 1 table 2 row 3")
        self.assertNotIn("total", hit["metadata"])

    def test_mixed_pages_inspection_and_atomicity(self):
        invoice(self.path)
        index(self.docs, self.store, self.config)
        previous = self.store.path.read_bytes()
        write_pdf(self.path, [(text(40, 720, "confidential"), 30), ("", 500),
                              (text(40, 720, "Page 3"), 500), ("", 0)])
        target = self.docs.parent / "no-db"
        output = subprocess.check_output([sys.executable, "-m", "src", "inspect-pdf", str(self.path)],
                                         env=dict(os.environ, RAG_DB=str(target)), text=True)
        self.assertNotIn("confidential", output)
        self.assertFalse(target.exists())
        report = json.loads(output)
        self.assertFalse(report["ready"])
        self.assertEqual([p["page"] for p in report["pages"] if p["problems"]], [2, 3, 4])
        with self.assertRaisesRegex(ValueError, "page 2 needs OCR"):
            index(self.docs, self.store, self.config)
        self.assertEqual(self.store.path.read_bytes(), previous)

    def test_ambiguous_grids_require_review(self):
        for headers in [("Item", "Qty", "Cost", "Cost"), ("Item", "", "Price", "Total"),
                        ("Support", "2", "10", "20")]:
            with self.subTest(headers=headers):
                write_pdf(self.path, [(grid(ITEMS, headers=headers), 0)])
                self.assertFalse(inspect_pdf(self.path)["ready"])
                with self.assertRaisesRegex(ValueError, "headers"):
                    list(sections(self.path))

    def test_borderless_falls_back_to_prose(self):
        write_pdf(self.path, [(text(40, 700, "Shipping 22.00"), 0)])
        part, = sections(self.path)
        self.assertEqual(part.provenance["kind"], "prose")
        self.assertIn("Shipping", part.text)

    def test_conflicting_invoice_labels_do_not_contaminate_rows(self):
        body = "\n".join([text(40, 750, "Invoice Number: LAB-1"),
                          text(40, 730, "Invoice Number: LAB-2"),
                          text(40, 710, "Vendor: Birch"), grid(ITEMS)])
        write_pdf(self.path, [(body, 0)])
        index(self.docs, self.store, self.config)
        hit, = retrieve(self.store, self.config, "Support", {})
        self.assertNotIn("invoice_number", hit["metadata"])
        self.assertNotIn("vendor", hit["metadata"])

    def test_corrupt_file(self):
        self.path.write_bytes(b"not a PDF")
        with self.assertRaisesRegex(ValueError, "cannot be parsed"):
            inspect_pdf(self.path)

    def test_merged_header(self):
        # Remove the top segment of the first internal divider.
        drawing = grid(ITEMS).replace("248 670 m", "248 634 m")
        write_pdf(self.path, [(drawing, 0)])
        with self.assertRaisesRegex(ValueError, "merged or irregular"):
            list(sections(self.path))
