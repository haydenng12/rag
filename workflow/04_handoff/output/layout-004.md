# layout-004 · Continuation

Digital grid extraction is available. See docs/README.md and workflow/03_verify/output/layout-004.md. Existing databases require a complete folder reindex for row provenance. Keep mixed-page rebuilds atomic.

Next run ocr-005. Read src/ingestion/ocr/README.md, src/ingestion/parsers/pdf.py, tests/integration/test_layout.py and evaluation/datasets/invoice_pdf.py. The current raster fixture checks detection only. Generate readable synthetic raster invoices with independent labels. Compare local OCR candidates on word and amount accuracy, page coordinates and failure handling. Keep optional dependencies isolated. Do not allow low-confidence or missing pages to silently replace complete data. Preserve python -m scripts.verify --heldout and python -m evaluation.benchmarks.layout. Human review pending.
