# Document intelligence roadmap and handoff

## Resume
Current task — reorganize the existing Python CLI and establish the agent workflow. Baseline b02625e on main, 14 offline tests passing. Read CONTEXT.md for routing. Phase numbers describe product milestones, independently of the reusable workflow stages.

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
