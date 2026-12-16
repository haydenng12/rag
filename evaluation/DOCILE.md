# DocILE research evaluation

**Status** — The researcher downloaded the annotated training and validation release and inspected one annotation file and one OCR file locally. This document records that inspection and the proposed evaluation. No adapter has been implemented, no corpus-wide integrity check has run and there are no DocILE performance results yet.

The first research question is how much useful evidence the existing digital PDF parser recovers across unfamiliar layouts. Measure that before selecting OCR or changing extraction rules. Keep [synthetic regression checks](README.md) for controlled failures and CI.

## Access and data handling

Use the approved local copy for non-commercial research only, under the terms granted by the dataset provider. Keep the dataset outside this public checkout. Do not commit tokens, download URLs containing credentials, original filenames, PDFs, OCR, annotations, document-level outputs or derived indexes. Keep processing local. Use synthetic examples in tests and publish only permitted, non-identifying summaries. Review separate permissions before commercial use.

## Reported inventory

| Local input | Reported size | Purpose |
|---|---:|---|
| `train.json` | 5,180 IDs | Development and controlled comparisons |
| `val.json` | 500 IDs | Locked evaluation after choices are frozen |
| `trainval.json` | 5,680 IDs | Combined inventory and structural checks only |
| `pdfs/` | 5,680 PDFs counted across the extraction | Original parser inputs |
| `annotations/` | Expected one JSON per ID | Reference fields, geometry and line groups |
| `ocr/` | Expected one JSON per ID | Precomputed machine readings for comparison |

The reported 11,363 JSON files equal twice 5,680 plus three split manifests. Matching totals cannot establish one-to-one pairing. The official 1,000-document test split is separate. The [DocILE paper](https://arxiv.org/html/2302.05658v2) describes the split design.

## Schema observed in the sample

| Path | Observed keys | Interpretation |
|---|---|---|
| `field_extractions[]` | `fieldtype`, `page`, `bbox`, `text` | Keep a list of occurrences with source locations |
| `line_item_extractions[]` | Same four keys plus `line_item_id` | Associate cells with their document and item while retaining page numbers |
| `line_item_headers[]` | Same five keys as item extractions | Preserve headers separately and inspect ID semantics before joining |
| `metadata` | `cluster_id`, `currency`, `document_type`, `language`, `original_filename`, `page_count`, `page_sizes_at_200dpi`, `page_to_table_grid`, `source` | Analyze document groups and validate coordinate transforms |
| `ocr.pages[]` | `page_idx`, `dimensions`, `orientation`, `language`, `blocks` | Inspect nested blocks and alignment before using OCR text |

The sample contained **17 field occurrences across 15 distinct types**. All 17 had nonblank text and a non-null box. Three occurrences were labeled `vendor_name`. A single value per field type would silently lose evidence. The sample did not establish that all boxes are valid or that item and header text is always available.

Observed types, grouped for mapping review:

- Identifiers and dates — `document_id`, `date_issue`, `customer_order_id`, `customer_id`.
- Parties — `vendor_name`, `vendor_address`, `customer_billing_name`, `customer_billing_address`.
- Amounts — `currency_code_amount_due`, `amount_total_gross`, `amount_due`.
- Payment details — `payment_reference`, `payment_terms`, `bank_num`, `account_num`.

Keep the manifest ID separate from the printed document ID. Gross total and outstanding balance are different targets. The current accounting rules can collapse both into `total`. Record that limitation in the baseline and do not give one prediction credit for both.

## eval-003 · Integrity and profiling

1. Verify unique IDs within each manifest, disjoint training and validation sets, and exact set equality between their union and trainval. Check for missing, unexpected, unreadable and duplicate inputs by ID. Record local checksums and release identity.
2. Trace page numbering, coordinate units, page dimensions and rotation through the [official toolkit](https://github.com/rossumai/docile) and representative training samples. Verify an overlay against our one-based PDF locations and top-origin boxes. Never assume equal coordinate systems.
3. Profile training data for field frequency, missing text, invalid geometry, repeated labels, item grouping, document types, languages, currencies, page counts and layout clusters. Inspect OCR block structure. Keep validation checks structural until evaluation.
4. Report layout exposure by counting training documents per validation cluster. Use zero, one to three, and four or more examples. Report missing or unrecognized cluster IDs separately. These groups measure layout exposure, not vendor independence.
5. Deliver a local integrity report, frozen split manifest and field mapping with explicit unsupported cases. Keep annotations and metadata out of parser input. Run the adapter on synthetic samples in CI without requiring DocILE access.

## eval-004 · Baseline and scoring

Freeze the current parser revision (9424a75), dependencies, field mapping and scoring rules before comparisons. Develop on training documents. Save predictions locally and inspect the validation results only after candidate choices are fixed. If validation findings drive more tuning, label further runs exploratory.

| Question | Inputs | Measures |
|---|---|---|
| What can the existing parser read? | PDFs alone | Document success, blocked pages, empty output, table coverage, latency and failure categories |
| Are fields and line items recovered? | Predictions paired with reference occurrences | One-to-one matches, per-field precision/recall/F1, correct item grouping and exact decimal amounts by currency |
| How much error comes from text recognition? | Same extractor with supplied OCR versus local OCR | Paired field results and character or word error only on independently transcribed, aligned regions |
| Does useful evidence reach the answer stage? | Later, a separate relevance set | Recall@5/10, MRR, NDCG@10, negative abstention and source support |

Count blocked documents in coverage. Show conditional quality on readable documents alongside end-to-end misses. Do not substitute supplied OCR for failed PDF parsing in the raw baseline. Report unsupported targets and missing reference values separately. DocILE's official localization and line-item tasks use specific matching rules. Use the official evaluator for comparable scores and label custom measures separately. Page-level prose hits alone cannot establish field localization.

For each experiment retain commit, dataset and split digests, software versions, settings, denominators, per-document errors, latency and resource use locally. Compare candidates on the same documents and estimate uncertainty with paired resampling by layout cluster. Record exclusions and the number of independent clusters.

## Later datasets

DocILE provides extraction labels. A retrieval benchmark still needs questions and relevance judgments. Separate generated questions from independently authored and reviewed questions, include unanswerable cases and keep reference answers out of the index. Evaluate [FinTabNet](https://github.com/microsoft/table-transformer) for financial tables and [FinanceBench](https://github.com/patronus-ai/financebench) for financial question answering after separate access and usage reviews. Neither is integrated.
