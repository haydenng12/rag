# eval-002 · Evidence

Clean local Git tree export, Python 3.12, synthetic files only. Both split digests verified. python -m scripts.check_context passed. python -m unittest discover -s tests passed 30 tests. python -m evaluation.benchmarks.smoke and python -m evaluation.benchmarks.challenge --split development / --split heldout reproduced all three reference JSON files byte for byte.

Held-out macro Recall@5 0.6607, Recall@10 0.8333, MRR 0.6361, NDCG@10 0.6720. Four of eight negative queries abstained. See evaluation/README.md for cases and scoring. Failures include unavailable revision tags, insurance synonyms, wrong currency and unrelated vendor topics. Groups share templates. No retrieval changes, live provider tests or evidence of deployment readiness. Local criteria satisfied. Human review pending.
