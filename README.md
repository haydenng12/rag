# rag

Search a folder of documents and inspect the exact page, record or passage behind each result. Start offline with the included synthetic ledger and insurance policy. Add an Ollama model for natural-language answers or select a hosted model explicitly.

## Try it on Windows

Run in PowerShell at the project root with Python 3.12 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src index demo examples
.\.venv\Scripts\python.exe -m src ask demo "When is INV-42 due?" --where currency=USD
.\.venv\Scripts\python.exe -m src ask demo "What does coverage exclude?" --where policy_id=P-11
```

The first query should return row 2 of ledger.csv with a due date of 2026-06-01. The second should find the flood exclusion in policy.md. The default returns ranked excerpts. To generate an answer after installing Ollama and pulling llama3.2, append `--provider local` to either query.

[Setup and model options](docs/SETUP.md) · [Architecture, metadata and limitations](docs/README.md)

**Data boundary** — This is a local single-operator CLI for trusted files. Each workspace has its own plaintext database. Anyone with filesystem access can read it. Before using live client records, arrange access controls, encrypted storage, backups and retention, and review any external processing. Keep private documents outside the repository. Check answers against originals.

## Development

Start with [the roadmap and current handoff](PLAN.md), [task routing](CONTEXT.md) and [module map](docs/MODULES.md). The [review workflow](workflow/README.md) explains the editable checkpoints. Run `python -m unittest discover -s tests -v` and `python -m evaluation.benchmarks.smoke` from the root.

See the [retrieval benchmark](evaluation/README.md) for synthetic evaluation commands, frozen reports and known failure cases.

Use `python -m src inspect-pdf invoice.pdf` to check a PDF before indexing. See [layout support and limits](docs/README.md#digital-pdf-layout) for row citations, mixed pages and reindexing.

## External research datasets

See [Windows download instructions](evaluation/DOWNLOADS.md) and the [evaluation plan](evaluation/EXTERNAL.md) for DocILE, FinTabNet.c and FinanceBench. External evaluation is planned. The CLI and tests require no research downloads.
