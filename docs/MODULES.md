# Module map

## Input
src/ingestion/connectors/folder.py handles discovery and sidecars. parsers/documents.py yields Section objects with location, text, provenance and optional page context. parsers/pdf.py owns grid extraction and page inspection. processing/extraction/metadata.py merges domain values and overrides. domains/base checks primitive values, accounting handles labeled fields and numeric/date normalization, insurance recognizes policy IDs. Keep schema changes consistent with querying/filtering/constraints.py. Test with tests/unit/test_metadata.py and tests/integration/test_pipeline.py.

## Index
src/rag/indexing/indexer.py assembles sections and processing/chunking/windows.py chunks. rag/embeddings/embedder.py consumes processing/normalization/tokenizer.py terms or calls Ollama. storage/vector_store.py atomically replaces snapshots and uses security/workspace.py for paths. Each row contains source, location, part, text, metadata, terms and vector. Changing row meaning requires a migration or explicit rebuild. Test integration and security suites.

## Search
src/querying/filtering/constraints.py validates filters and exact mixed identifiers. rag/retrieval/retriever.py selects workspace rows before rag/fusion/scoring.py ranks them. Scoring consumes fresh row dictionaries and strips vectors. Preserve source, location, part, text, metadata and score. Use integration tests and the evaluation suite.

## Answer
src/inference/inference_engine.py calls core/models/model_factory.py. core/providers implement core/interfaces/base_llm.py. prompts/chain.py sends evidence and prompts/templates.py supplies policy. verification/response_parser.py checks cited IDs only. Do not claim factual validation. Run integration generation and bad citation tests.

## Entry points
src/__main__.py owns CLI arguments and uses observability/logging_config.py. Keep scripts/build_embeddings.py and scripts/cleanup.py aligned. Test tests/end_to_end/test_cli.py. Python 3.12+, commands run from project root. The supported surface is the CLI. Internal Python imports changed from the flat layout.

## Evaluation
evaluation/datasets/smoke.json defines questions, optional filters and expected relative file#location keys. evaluation/benchmarks/smoke.py ranks five hits using a temporary database. evaluation/metrics/ranking.py measures recall and reciprocal rank for positives and abstention for negatives. evaluation/reports/baseline.json is the reviewed comparison target only after human review. Compare cases before updating it. Test tests/unit/test_ranking.py.

For eval-002 read [the challenge protocol](../evaluation/README.md). The development replay and group integrity checks are in tests/integration/test_challenge.py. Analytical cutoffs and duplicate scoring are in tests/unit/test_challenge.py. Keep held-out evaluation out of routine tuning.
