# Document intelligence roadmap and handoff

## Resume
**structure-001 published on main at 1e38aca · human review pending · Phase 1 partial.** The baseline was b02625e. The CLI, SQLite snapshots and offline defaults remain. Internal import paths changed. See [handoff](workflow/04_handoff/output/structure-001.md) and [verification](workflow/03_verify/output/structure-001.md).

**Active: eval-002 — fixtures frozen, measurement pending** — start [scope](workflow/01_scope/CONTEXT.md) using [Evaluation](docs/MODULES.md#evaluation) and evaluation/datasets/smoke.json. Define a separate synthetic challenge set with more than five competing records per query, negatives, duplicates, revision conflicts, mixed currencies, multiple workspaces and paraphrases. Freeze development and held-out splits before tuning. Capture per-query failures, Recall@5/10, MRR, NDCG@10 and negative abstention. Preserve the smoke set. No external providers needed.

Run from the repository root with Python 3.12 and requirements.txt installed. Use python -m scripts.check_context, python -m unittest discover -s tests -v and python -m evaluation.benchmarks.smoke. Check the latest Actions result separately. [Hosted run 49720217975](https://github.com/haydenng12/rag/actions/runs/49720217975) failed without recorded steps. Check run annotations before changing tests. No customer data, authentication, OCR, automated financial calculations or claim verification are available for a pilot yet.

## Foundation checklist

- [x] Package boundaries, module map, stage contracts and editable review records
- [x] Offline CLI, regression suites and synthetic retrieval smoke baseline
- [ ] Representative held-out evaluation and failure analysis (eval-002)
- [ ] Verify hosted CI and document reproducible integration environments

## Milestones

- [ ] **1 · Foundations** — separate module contracts, add stage routing, synthetic fixtures, labeled retrieval evaluation and reproducible benchmarks. Exit with documented baselines and failure examples.
- [ ] **2 · Document intelligence** — classify files, compare OCR and layout parsers on scans and tables, preserve page boxes and headers. Test partial scans, merged cells, formula caches and parent/child context. Exit with measured OCR and row fidelity.
- [ ] **3 · Metadata** — version universal, accounting and insurance schemas. Capture entity, period, accounts, amounts, tax, line items, policy coverage and field provenance. Combine native values, rules and constrained extraction. Validate totals and route uncertain or conflicting values for review. Measure field precision and recall.
- [ ] **4 · Storage and security** — migrate via tested rollback to PostgreSQL and pgvector. Add incremental hashes, revisions, duplicate detection and deletion. Enforce authentication, MFA, tenant/client/document authorization and RLS before every lookup. Test denied access, backups, encryption, retention, redaction and audit trails.
- [ ] **5 · Retrieval** — plan natural-language filters with validated dates, aliases, fiscal calendars, ranges and typed operators. Compare BM25, dense retrieval, rank fusion, reranking and parent expansion against Phase 1. Evaluate identifier misses, multilingual questions, latency and cost on held-out queries.
- [ ] **6 · Analytics** — route exhaustive queries to authorized structured records. Use validated parameterized operations, Decimal, explicit currency, version and completeness checks. Reconcile against known ledger totals with duplicates, credits and missing records.
- [ ] **7 · Trusted generation** — check each claim, number and date against evidence. Report contradictory or incomplete sources and abstain when necessary. Measure citation support, unsupported answers and prompt injection resilience.
- [ ] **8 · Product** — expose authorized FastAPI operations and React upload, review, chat and source highlighting. Verify complete accountant workflows including corrections and permission changes.
- [ ] **9 · Hardening** — monitor quality, costs, latency and failures without logging client text. Exercise queues, retries, restore, incident response, load tests and independent security review.
- [ ] **10 · Controlled pilot** — agree on permitted data and success thresholds with the firm, obtain approval, run a supervised pilot with rollback, record accountant corrections and compare with manual work. Expand to insurance only after validating domain isolation.

## Change log
- M0 · Confirmed the local Git tree matches the published baseline. Ran python -m unittest discover -s tests (14 passed). No live services or client records required.
- M1 · Split provider selection, document readers, metadata, normalization, chunking, storage, filtering, scoring and citation checks. All 14 original cases pass with new imports. Explicit Policy Number and Policy ID labels now enrich insurance records. Reindex to backfill these fields. CLI and SQLite row format unchanged.
- M2 · Separated logging and workspace path checks, rejected SQLite symlink aliases and split test suites. 20 tests passed including real CLI indexing, search and cleanup in a temporary directory. Workspace checks do not authenticate users.
- M3 · Added six synthetic retrieval questions, separate ranking metrics and evaluation/reports/baseline.json. Reproduce with python -m evaluation.benchmarks.smoke. The three-record corpus is too small for quality claims. Expand before tuning.
- M4 · Added shared agent identity, routing, module ownership and recovery instructions. The numbered workflow is for engineering handoffs. Application queries remain independent.
- M5 · Added four stage contracts, separate rules, editable structure-001 artifacts and explicit design-only boundaries for later phases. No human review claimed.
- M6 · Added context validation, missing-input regression, benchmark replay and CI checks. Clean exported tree passed 25 tests on Python 3.12.16. Benchmark replay matched the stored JSON byte for byte. Next run eval-002.
- M7 · Published runtime cf8a1f7 and workflow 1e38aca with matching local and GitHub tree hashes. Job 153161722268 returned no steps and BlobNotFound on log retrieval. Cause unknown. Local checks remain reproducible. Track hosted validation separately from eval-002.
- E1 · Scoped eval-002 against 32b4923. Next freeze synthetic labels before measuring.
- E2 · Froze 80 synthetic sources and 64 queries across four workspaces before measuring. SHA256SUMS pins both splits. Next implement scoring without changing retrieval.
