# eval-002 · Handoff

Completed offline evaluation on the unchanged 32b4923 retriever. See workflow/03_verify/output/eval-002.md and evaluation/README.md. Use python -m evaluation.benchmarks.challenge for development. Keep held-out labels out of tuning. Regression tests preserve current behavior and need explicit review when future fixes change rankings. The suite does not solve the identified retrieval errors.

Next run ci-003. Scope hosted validation from .github/workflows/tests.yml, requirements.txt and the latest Actions annotations. Reproduce installation and the full test suite in a clean Python 3.12 environment. Record the hosted result or the concrete blocker. Preserve local checks regardless of platform availability. Phase 2 starts with layout extraction fixtures once foundations are settled. Human review pending.
