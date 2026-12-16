# layout-004 · Verification

Python 3.12 isolated run of python -m scripts.verify --heldout passed pip check, ICM validation, 40 tests and the original held-out JSON replay. python -m evaluation.benchmarks.layout yielded 5/5 exact rows, 20/20 header associations and 20/20 labeled cells. The old reader kept four rows on a single line. Its line continuity measure does not establish column accuracy.

Mixed input inspection found the image-only, large-image-plus-text and blank pages. Failed indexing preserved the previous database bytes. Tests cover coordinates, duplicate labels, merged headers, conflicting IDs and the prose fallback. Only synthetic layouts were tested. No OCR, client data, hosted inference or production validation. Human review pending.
