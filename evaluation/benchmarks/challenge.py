"""Offline evaluation through the public indexing and retrieval functions."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from evaluation.metrics.challenge import measure, summarize
from src.rag.indexing.indexer import index
from src.rag.retrieval.retriever import retrieve
from src.storage.vector_store import Store

ROOT = Path("evaluation/datasets/challenge")
CONFIG = {"embedding": "sparse"}


def load_split(split):
    path = ROOT / f"{split}.json"
    payload = path.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if f"{digest}  {path.as_posix()}" not in (ROOT / "SHA256SUMS").read_text().splitlines():
        raise ValueError(f"Fixture digest mismatch for {split}")
    return digest, json.loads(payload)


def run_case(store, group, case):
    records = group["records"]
    hits = retrieve(store, CONFIG, case["question"], case["filters"], limit=20)
    ranked = []
    for hit in hits:
        position = int(Path(hit["source"]).stem)
        if records[position] != hit["text"]:
            raise ValueError("Hit does not belong to the expected workspace and source")
        # An identical copy earns the same relevance credit, at its original rank.
        ranked.append(records.index(hit["text"]))
    expected = case["expected"]
    metrics = measure(expected, ranked)
    issues = []
    if not expected and ranked:
        issues.append("false_positive")
    if expected and not ranked:
        issues.append("empty")
    if expected and ranked and ranked[0] not in expected:
        issues.append("wrong_first")
    if set(expected) - set(ranked[:10]):
        issues.append("missing_at_10")
    if len(set(ranked[:10])) < len(ranked[:10]):
        issues.append("duplicate_at_10")
    return {
        "id": group["workspace"] + "/" + case["tag"],
        **case, "ranked": ranked, "metrics": metrics, "issues": issues,
    }


def evaluate(split):
    digest, groups = load_split(split)
    results = []
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for group in groups:
            name = group["workspace"]
            folder = root / name
            folder.mkdir()
            for i, record in enumerate(group["records"]):
                (folder / f"{i:02}.txt").write_text(record, encoding="utf8")
            counts = index(folder, Store(root, name), CONFIG)
            if not 10 < counts["documents"] == counts["chunks"] <= 20:
                raise ValueError("Full ranking requires 11–20 single-chunk records")
        for group in groups:
            store = Store(root, group["workspace"])
            results.extend(run_case(store, group, case) for case in group["cases"])
    return {"split": split, "sha256": digest, "summary": summarize(results), "cases": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "heldout"), default="development")
    print(json.dumps(evaluate(parser.parse_args().split), indent=2))
