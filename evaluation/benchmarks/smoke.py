"""Deterministic, local retrieval check. No model or existing index is used."""
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from evaluation.metrics.ranking import score
from src.rag.indexing.indexer import index
from src.rag.retrieval.retriever import retrieve
from src.storage.vector_store import Store


def evaluate():
    cases = json.loads(Path("evaluation/datasets/smoke.json").read_text())
    config = {"embedding": "sparse"}
    with TemporaryDirectory() as root:
        store = Store(Path(root), "smoke")
        index(Path("examples"), store, config)
        for case in cases:
            hits = retrieve(store, config, case["question"], case.get("filters", {}), 5)
            keys = [hit["source"] + "#" + hit["location"] for hit in hits]
            case.update(score(case["expected"], keys), retrieved=keys)
    return {"summary": {key: mean(c[key] for c in cases if key in c)
                        for key in ("recall_at_5", "reciprocal_rank", "abstained")},
            "cases": cases}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
