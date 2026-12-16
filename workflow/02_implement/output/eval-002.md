# eval-002 · Change manifest

Frozen inputs in evaluation/datasets/challenge/ contain four client groups, 20 single-chunk files each and 16 cases per group. SHA256SUMS plus .gitattributes protect replay across platforms. evaluation/benchmarks/challenge.py indexes synthetic files into temporary SQLite workspaces. evaluation/metrics/challenge.py separates ranking from negative abstention. No src or smoke edits. Run python -m unittest discover -s tests -p test_challenge.py and python -m evaluation.benchmarks.challenge. For final validation append --split heldout. Compare per-case JSON with evaluation/reports/. Human review pending.

The isolated context fixture in tests/unit/test_context.py now copies the new benchmark guide linked by docs/MODULES.md.
