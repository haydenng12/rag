"""Rank physical hits, awarding each distinct relevant record credit once."""
from math import log2
from statistics import mean


def measure(expected, ranked):
    relevant = set(expected)
    if not relevant:
        return {"abstained": not ranked}
    remaining = relevant.copy()
    ranks = []
    for position, key in enumerate(ranked, 1):
        if key in remaining:
            ranks.append(position)
            remaining.remove(key)

    def dcg(positions):
        return sum(1 / log2(i + 1) for i in positions if i <= 10)

    return {
        "recall_at_5": sum(i <= 5 for i in ranks) / len(relevant),
        "recall_at_10": sum(i <= 10 for i in ranks) / len(relevant),
        "reciprocal_rank": 1 / ranks[0] if ranks else 0,
        "ndcg_at_10": dcg(ranks) / dcg(range(1, min(len(relevant), 10) + 1)),
    }


def summarize(cases):
    positives = [c["metrics"] for c in cases if c["expected"]]
    negatives = [c["metrics"] for c in cases if not c["expected"]]
    return {
        "positives": len(positives),
        "negatives": len(negatives),
        "recall_at_5": mean(p["recall_at_5"] for p in positives),
        "recall_at_10": mean(p["recall_at_10"] for p in positives),
        "mrr": mean(p["reciprocal_rank"] for p in positives),
        "ndcg_at_10": mean(p["ndcg_at_10"] for p in positives),
        "negative_abstention": mean(int(n["abstained"]) for n in negatives),
    }
