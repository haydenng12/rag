# How the pipeline works

1. **Processing** reads UTF-8 text, Markdown, text PDFs, DOCX paragraphs and tables, CSV and XLSX. The first table row supplies headers. Each subsequent record is rendered as labeled values. PDF pages and records stay separate. Longer sections split at 240 words with 32 words of overlap.
2. **Indexing** stores chunks, relative paths, locations, metadata and vectors together in SQLite under data/vectordb. Replacements use one transaction. The cache and embeddings directories are reserved for optional exports. There is no duplicate response cache.
3. **Retrieval** applies all metadata filters before scoring. Terms containing both letters and digits require at least one exact identifier match. Sparse cosine uses log term frequency and inverse document frequency over the filtered chunks. Optional Ollama vectors contribute 55% of hybrid scores. Semantic-only matches require cosine of at least 0.45. Tune this heuristic on representative queries. The implementation scans the workspace in memory and targets small collections.
4. **Inference** selects a provider via core/models/model_factory.py. The prompt treats retrieved content as untrusted evidence. The parser rejects out-of-range citation IDs and abstains on missing citations. ID validation cannot establish factual support. Top results may omit records, so use a ledger query for exhaustive sums or reconciliation.

## Metadata

Automatic extraction recognizes labeled lines such as Invoice Number, Vendor, Invoice Date, Due Date, Tax Year, Period, Account, Entity, Currency, Tax, Total, Status and Document Type followed by a colon. See src/domains/accounting/schema.py for aliases. Extraction applies to the current page, record or body. Unsupported values remain in the source text. For reliable document-wide tags, place a JSON file beside the original, for example statement.pdf.json alongside statement.pdf.

```json
{
  "entity": "Example LLC",
  "document_type": "statement",
  "tax_year": 2026,
  "period": "2026-Q2",
  "currency": "USD",
  "department": "operations",
  "engagement_id": "E-108"
}
```

Sidecar keys override extracted fields across all sections. Use lowercase snake_case keys and string or integer values. Quote decimal amounts and IDs with leading zeros. Use YYYY-MM-DD for invoice and due dates. Filters are case-insensitive exact text matches, including decimal places. Repeat --where for intersection. Use --limit 1 through 20 to set the result count. Other domains can supply their own keys without schema changes.

## Reading limitations

Use clean tabular exports. Excel reads cached values across all sheets, including hidden sheets. Missing formula caches, embedded images, headers and footers may be omitted. Image-only PDF pages require external OCR. Check mixed-page PDFs manually for incomplete extraction. Unsupported file extensions are skipped. Use a dedicated input folder with only the intended records. Workspace names select files and provide no authentication.

## Digital PDF layout

Run `python -m src inspect-pdf invoice.pdf` before indexing. The JSON output includes page numbers, image counts, row counts and blocking problems without extracted text. A successful inspection command can still return `ready: false`. Check the field. This is a layout diagnostic, not proof of accurate extraction.

The parser reads detected rectangular grids with at least two rows and columns. Use a single header row with distinct textual labels. Each nonempty data row gets its own section with labeled values. Wrapped text is joined with spaces. Empty cells remain in provenance. Page text outside grids stays separate. Metadata from page prose flows to rows on the same page, excluding total and tax. Multiple distinct labeled invoice IDs suppress accounting extraction for that section. Explicit sidecars override automatic values. Verify pages with several entities manually.

Each PDF hit includes a provenance object. Page, table and physical row numbers start at one, including the header row. Boxes use pdfplumber coordinates in PDF points, ordered left, top, right, bottom. The page box gives the coordinate frame. A row hit includes header and row boxes and an ordered list of column labels, empty flags and cell boxes. If a long row spans multiple chunks, all point to the original row. Rebuild existing workspaces from their complete input folders to add these fields. Older snapshots remain readable.

The indexer stops before replacing a workspace on unreadable pages, detected irregular grids or ambiguous headers. An image covering at least 20% of a page alongside selectable text triggers review, even when an OCR layer is present. Smaller images or a mosaic may go unnoticed. Blank pages require removal or review. Borderless tables may appear as prose. Alphabetic data in a headerless grid can resemble headers. Verify visually before relying on amounts. OCR, cross-page table stitching and merged-cell reconstruction remain future work.
