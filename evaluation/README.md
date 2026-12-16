# Offline retrieval evaluation

For real-document research, start with [Windows downloads](DOWNLOADS.md), [DocILE](DOCILE.md) and [the external evaluation protocol](EXTERNAL.md). The commands below cover synthetic data only.

Run from the repository root with Python 3.12 and requirements.txt installed. No API key or external dataset is required.

```sh
python -m evaluation.benchmarks.smoke
python -m evaluation.benchmarks.challenge
python -m evaluation.benchmarks.challenge --split heldout
```

Development is the default. Compare a candidate against the stored [development report](reports/development.json) on that split. Freeze the candidate before final evaluation. Keep [held-out results](reports/heldout.json) separate. Do not silently regenerate digests, labels or expected rankings when a test fails. Version intentionally changed datasets separately. Since these baseline errors have been inspected, reserve fresh unseen cases for future claims of generalization.

## Protocol

Each split in [datasets/challenge](datasets/challenge) has two separate workspaces. Each contains 20 synthetic plain text files, including one identical pair, and 16 questions. Workspace names, source text and question strings differ across splits. Templates are deliberately shared and repeated, so the 64 cases are correlated. They are engineering probes, not a sample of accountant traffic. SHA256SUMS records the frozen bytes. Only synthetic data is materialized, in a temporary directory.

Case IDs combine workspace and tag. Array offsets are zero-based document IDs. For example, elm/duplicate targets record 6. Records 6 and 7 are identical and both map to 6. Records 0 and 1 are distinct invoice revisions. For latest-only questions, only 0 is relevant. For history both are relevant. Labels represent intended answers even when the current parser cannot express the requested filter. Every query starts with 20 sources before metadata and identifier restrictions. One chunk per source and limit 20 allow full reciprocal rank over all returned hits.

The runner calls the existing sparse indexer and retriever. Ranked IDs preserve actual positions. Repeated copies consume rank slots but earn credit only once. Per positive query, recall is distinct relevant hits through k divided by relevant count. MRR averages reciprocal first relevant position with zero for no match. Binary NDCG@10 discounts each new relevant hit by 1/log2(rank + 1) and divides by ideal DCG. Average positive metrics over 24 questions per split. Negative abstention counts empty result lists among eight negatives separately. No answer model is invoked.

Look at expected, ranked, metrics and issues together. Issues flag empty positives, wrong first hits, missing evidence through ten, duplicate top-ten hits and nonempty negative results. They are diagnostic and can overlap. Ranking metrics cannot certify financial completeness, version selection, access control or generated answers.

## Baseline on 32b4923

| Split | Recall@5 | Recall@10 | MRR | NDCG@10 | Negative abstention |
|---|---:|---:|---:|---:|---:|
| Development | 0.7143 | 0.8333 | 0.7583 | 0.7669 | 4/8 |
| Held out | 0.6607 | 0.8333 | 0.6361 | 0.6720 | 4/8 |

- Both splits missed both insurance paraphrases and both explicit revision filters. Revision appears in the text but the accounting extractor's FIELDS omits it. The exact filter excludes rows with no such metadata.
- Missing and foreign invoice IDs yielded empty results. Unsupported vendor topics and nonexistent GBP requests returned irrelevant matches. Free text currency names do not enforce currency filters.
- In elm/currency, record 11 ranks fifth for “euros”. In elm/status, the two settled invoices rank third and seventh. In elm/paraphrase, signature instructions rank tenth. Shared vendor terms can dominate meaning.
- Duplicate copies both surface. Current and superseded versions can coexist in results. A correct first hit does not establish that the system understands supersession.

## PDF layout probe

Run `python -m evaluation.benchmarks.layout`. The fixture draws two synthetic digital invoices on separate pages with 5 line items, 4 columns, a wrapped description, a signed credit, blanks, a zero and a thousands separator. The expected values and positions come from the drawing inputs. Each cell must match its physical row, column, normalized header, empty state and normalized text. Exact rows require all columns. Test coordinates, mixed pages and error handling separately with `python -m unittest discover -s tests -p test_layout.py`.

The prior pypdf reader kept 4 of 5 visible rows on a single line, without explicit cell associations. This diagnostic measures line continuity only. The new reader recovered 5 of 5 exact rows and 20 of 20 labeled cells on this fixture. These are regression checks for one layout family, not field accuracy estimates. See [sample output](reports/layout.json).
