# External evaluation protocol

**Planning status.** Only the DocILE inventory and sample schema have been reported locally. FinTabNet.c and FinanceBench acquisition is unconfirmed. No external adapter, model run or score is included. Follow the [Windows download guide](DOWNLOADS.md). Keep [synthetic tests](README.md) deterministic and independent of external data.

| Research question | Input available to the system | Reference reserved for scoring |
|---|---|---|
| Can we extract invoice fields and associate line items? | DocILE PDFs, or supplied OCR in a separate track | [DocILE](DOCILE.md) fields, geometry and item groups |
| Can we reconstruct rows, columns and headers? | FinTabNet.c table images or matched source pages, depending on inventory | Cell coordinates, spans, header roles and text where present |
| Can we retrieve supporting pages and answer financial questions? | FinanceBench filing PDFs and question text | Evidence document/page pairs, reference answers and justifications |

Use only approved research copies. Keep documents, raw labels, access tokens, per-case outputs, embeddings and indexes outside the public checkout. Keep external evaluation local and opt-in. Record source URLs, revision, acquisition date, applicable terms, hashes, file counts and exclusions in a private manifest. Publish only permitted summaries. Review rights separately for commercial use. No external dataset is required for CI.

## FinTabNet.c · Table structure

The [2023 release](https://huggingface.co/datasets/bsmock/FinTabNet.c) applies corrections and drops some original samples. Report the full version name and cite [Smock, Pesala and Abraham](https://arxiv.org/abs/2303.00716). Never use the original FinTabNet sample count as this release's denominator.

1. Inventory both archives. Inspect split labels and table identifiers, then verify image, structure and page annotation correspondence. Check for missing files, duplicate keys, tables spanning multiple rows or columns and unmatched pages. Preserve source IDs before any normalization.
2. Read cell row and column memberships, column-header and projected-row-header flags, bounding boxes and available text. Check empty cells, coordinate units, crop offsets, scale and rotation visually on development samples. Distinguish structural blanks from missing text.
3. Preserve published splits wherever supplied. Check for report overlap across splits. If no split mapping exists for a task, freeze a separate split grouped by issuer and report before tuning and disclose that it is custom.
4. Score structural recognition on table crops separately from detection on complete pages. Image inputs require an image-capable candidate. The existing digital parser needs matching native PDFs. When absent, mark that track unavailable. Do not generate PDFs from reference cells or use label text as model input.
5. Report matched and excluded counts, exact grid recovery, row/column span and header F1, and exact numeric-cell matches with explicit scale and sign. Count missed and extra cells. Use one-to-one alignment and document matching thresholds before running. Consider GriTS topology, location and content when compatible with the [reference implementation](https://github.com/microsoft/table-transformer). Score text only where reliable references exist.

## FinanceBench · Retrieval and answers

Use the [Patronus AI public sample](https://github.com/patronus-ai/financebench) of 150 annotated questions. The [dataset card](https://huggingface.co/datasets/PatronusAI/financebench) lists CC BY-NC 4.0. Attribute the creators and identify modifications. Track rights for filing PDFs independently.

1. Parse the question JSONL and document metadata JSONL separately. Treat financebench_id as an opaque string. Verify IDs, PDF signatures, readable page counts, evidence lists and document joins. Preserve all evidence entries. Resolve each evidence_doc_name independently of the question's doc_name.
2. Keep evidence_page_num zero-based in the manifest. Add one exactly once when comparing with one-based PDF locations. Check bounds and spot-check page content against evidence text. Use physical PDF pages rather than printed page labels. Flag suspected reference errors for review without silently changing labels.
3. Freeze the sample for final evaluation. Develop retrieval on separate material. If any public cases inform tuning, record their IDs and split by company before comparison. Report that result as a custom split. Never pass answers, evidence, justifications or gold page restrictions to the normal retrieval path.
4. Use all eligible PDFs in one searchable corpus for the primary run. Report known-document search separately as a diagnostic. Collapse chunk hits to distinct document/page pairs in first-hit order. Deduplicate gold pairs. Compute per-question Recall@5/10, MRR, binary NDCG@10 and all-evidence coverage. Report the denominator and include ingestion failures as misses in end-to-end scores.
5. Compare answer quality with retrieved evidence versus supplied evidence in a separate oracle run. Check numerical answers for sign, units, scale, reporting period and rounding. Review narrative claims and citation support with a frozen rubric. Report unsupported answers and abstentions separately. Do not infer unanswerable-query accuracy from answerable questions.

## Reproducibility and decision rules

Freeze the code revision, input manifest, preprocessing, thresholds, split assignments, model settings and evaluation rubric before final comparisons. Keep raw predictions private. Report per-task baselines and paired changes, failure categories, latency, resource costs and uncertainty. Resample by layout cluster for DocILE, report or issuer for FinTabNet.c and company for FinanceBench. Identify small subgroups. Keep each task's metrics separate. A strong table score alone cannot establish reliable financial answers.
