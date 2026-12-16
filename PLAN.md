# Document intelligence roadmap and handoff

## Resume
**Phase 2 · external research design documented.** Read the [download guide](evaluation/DOWNLOADS.md), [three-dataset protocol](evaluation/EXTERNAL.md), [DocILE inspection](evaluation/DOCILE.md) and [handoff](workflow/04_handoff/output/external-plan.md). Only DocILE inventory and sample inspection have been reported. No external evaluation has run.

**Current checkpoint** — confirm FinanceBench counts and FinTabNet.c hashes and inventory. Keep all files outside Git. Implementation starts only when requested. The next engineering task is eval-003. Preserve the parser at 9424a75 and existing synthetic baselines.

## Research sequence across milestones 2, 3 and 5

| Order | Planned work | Completion evidence |
|---|---|---|
| 1 · eval-003 | Validate datasets in stages, beginning with DocILE | Private manifests, DocILE joins and geometry, FinTabNet.c modality and split audit, FinanceBench evidence-page joins |
| 2 · eval-004 | Freeze existing system baselines | DocILE extraction, FinanceBench page retrieval and compatible table inputs only. Report unavailable tracks and blocked documents |
| 3 · ocr-005 | Compare local OCR options and supplied OCR | Paired recognition and amount accuracy, latency, confidence and review behavior |
| 4 · layout-006 | Address measured layout failures | Compare on the same documents, add targeted regression cases and score FinTabNet.c structure separately from page detection |
| 5 · metadata-007 | Compare rules, layout-aware methods and constrained extraction | Per-field accuracy and provenance with fixed OCR inputs |
| 6 · retrieval-008 | Build real-document relevance judgments | Reviewed queries, negatives, retrieval metrics and FinanceBench shared-corpus page retrieval and separate known-document diagnostics |
| 7 · eval-009 | Compare components and ablations | Paired uncertainty intervals, subgroup errors, runtime costs and reproducible conclusions. Carry FinanceBench answer and citation checks into milestone 7 |

These work items refine the ten milestones below. The research sequence does not authorize live client processing or deployment. Use training data for iteration and reserve validation for frozen comparisons.

## Document intelligence checklist

- [x] Ruled digital PDF grids, row and cell locations, mixed-page diagnostics and synthetic fidelity probe
- [ ] Local OCR evaluation, confidence and reviewed fallback
- [ ] Complex spreadsheets, merged cells, formula caches and multi-page or borderless tables
- [ ] Structure-aware parent and child retrieval with fidelity tests across formats

## Foundation checklist

- [x] Package boundaries, module map, stage contracts and editable review records
- [x] Offline CLI, regression suites and synthetic retrieval smoke baseline
- [x] Synthetic held-out evaluation and failure analysis (eval-002)
- [x] Document and test isolated Python verification
- [x] Confirm successful hosted verification on main

## Milestones

- [x] **1 · Foundations** — separate module contracts, add stage routing, synthetic fixtures, labeled retrieval evaluation and reproducible benchmarks. Exit with documented baselines and failure examples.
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
- E3 · Added full-ranking evaluator and analytical metric tests. Development Recall@10 0.8333. No tuning. Next verify held-out replay and inspect errors.
- E4 · Verified clean export with 30 tests and identical smoke and challenge reports. Held-out negative abstention 4/8. See evaluation/README.md for limitations.
- E5 · Recorded eval-002 handoff. Next ci-003. Runtime fixes belong to the metadata and retrieval milestones.
- E6 · Final export caught a missing evaluation README in the isolated context-test fixture. Included the linked file and reran the clean checks.
- C1 · Scoped isolated installation and hosted diagnostics on a56cc83.
- C2 · Verified the original tests on an isolated install. Pinned the eight resolved transitive dependencies and unified local and hosted verification.
- C3 · Confirmed pre-execution restriction via Actions annotation. Documented clean and offline verification, manual dispatch and layout-004 handoff.
- C4 · Actions run 49722260765 on 5278674 passed, including the isolated verification step. Phase 1 complete. Continue with layout-004.
- L1 · Scoped layout-004 against 5afc8f6. Inspect synthetic digital and mixed documents before selecting OCR.
- L2 · Added digital grid extraction, cell evidence, mixed-page inspection, atomic rejection and synthetic layout evaluation. Next run isolated regression checks.
- L3 · Verified 40 tests and unchanged held-out replay. Synthetic layout probe recovered all 20 labeled cells. Continue with ocr-005.
- D1 · Documented the reported DocILE sample and moved eval-003 and eval-004 ahead of OCR. Research plan only. No corpus verification or runtime changes.
- D2 · Added Windows acquisition and research protocols for FinTabNet.c and FinanceBench. Pending local confirmation. No code or data changes.
