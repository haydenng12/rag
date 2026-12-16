def score(expected, retrieved):
    if not expected:
        return {"abstained": not retrieved}
    first = next((i for i, key in enumerate(retrieved, 1) if key in expected), None)
    return {
        "recall_at_5": len(set(expected).intersection(retrieved)) / len(set(expected)),
        "reciprocal_rank": 1 / first if first else 0,
    }
