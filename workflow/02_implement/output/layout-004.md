# layout-004 · Implementation

The Section contract in src/ingestion/parsers/section.py carries text, location, optional provenance and parent text. pdf.py handles ruled grids, excluded prose regions and page diagnostics. The connector enriches page-scoped metadata and the indexer persists geometry separately from filters. Reindex to backfill. No schema migration required. Added inspect-pdf, pinned pdfplumber and its dependencies, and corrected the earlier synthetic PDF fixture to use an indirect stream object so both readers can parse it.

Run python -m evaluation.benchmarks.layout and python -m scripts.verify --heldout. Review tests/integration/test_layout.py, docs/README.md and evaluation/README.md. Human review pending.
