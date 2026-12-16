# Setup

Use Python 3.12+ from the repository root. On Windows follow the [quickstart](../README.md) and substitute the virtual environment's python.exe for python below. On macOS or Linux run these commands.

```sh
sh scripts/setup_env.sh
. .venv/bin/activate
python -m unittest discover -s tests -v
python -m src index demo examples
python -m src ask demo "What is the total for INV-42?" --where tax_year=2026 --where status=open
```

## Generate answers locally

Start Ollama on the same machine and run `ollama pull llama3.2`. Use `python -m src ask demo "When is INV-42 due?" --provider local`. The response includes the model answer and cited passages. For hybrid retrieval, run `ollama pull nomic-embed-text`, change embedding in config/model_config.yaml to nomic-embed-text and rerun the index command. Use the same embedding model for querying. Changing the generation model does not require a rebuild.

## Optional hosted generation

Set OPENAI_API_KEY for `--provider gpt` or ANTHROPIC_API_KEY for `--provider claude` in the process environment. Choose an available model ID in config/model_config.yaml. Hosted generation sends the question, retrieved text and metadata to that provider. A custom Ollama URL also receives document text during dense indexing and queries during search. Never commit credentials. Network and model errors stop the command.

## Docker offline demo

```sh
docker compose build
docker compose run --rm rag index demo examples
docker compose run --rm rag ask demo "When is INV-42 due?"
```

Compose persists indexes in a named volume and mounts ./documents read-only at /documents. Container localhost is separate from host Ollama. Use native Python for the local model examples above.

## Manage workspaces

Index one complete client folder per workspace, e.g. `python -m src index client_a ../records/client_a`. Rerun after edits or deletions. A successful index replaces the entire workspace. Empty inputs and failed rebuilds preserve existing records. For an intentional purge, stop readers and writers and use `python -m scripts.cleanup client_a --confirm client_a`. This removes the derived database only and does not securely erase storage or backups. Set RAG_DB to relocate the database directory.

## Reproduce continuous integration

From a clean checkout with Python 3.12, run `py -3.12 -m scripts.verify` on Windows or `python3.12 -m scripts.verify` on Linux/macOS. The command creates and removes its own virtual environment. It installs five direct requirements and constrains eight transitive packages, runs pip check, prints installed versions, checks workflow context and runs all tests. Tests include smoke and development replay. Add `--heldout` for final benchmark verification only. No provider keys or client files are needed.

To prepare for offline use, download wheels on a compatible machine with the same Python, OS and architecture. Store them outside the checkout.

```sh
python3.12 -m pip download --only-binary=:all: -r requirements.txt -c constraints-ci.txt -d ../rag-wheels
python3.12 -m scripts.verify --wheelhouse ../rag-wheels --heldout
```

The constraints pin versions, not artifact hashes or a specific OS image. When requirements change, resolve in a clean 3.12 environment, inspect pip freeze, update transitive pins and rerun verification. Do not update reference outputs just to pass a check.

GitHub Actions runs the same command without the held-out switch. If a job has no steps, inspect the run summary annotations before debugging Python. After the startup issue is resolved, use Actions → Pipeline tests → Run workflow on main. Record the revision and the verification step result.
