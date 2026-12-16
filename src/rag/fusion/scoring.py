import math
from collections import Counter


def rank(rows, query, vector, limit):
    df = Counter(term for row in rows for term in row["terms"])
    weights = {t: 1 + math.log((1 + len(rows)) / (1 + count)) for t, count in df.items()}

    def norm(terms):
        return math.sqrt(sum((weights.get(t, 1) * v) ** 2 for t, v in terms.items())) or 1

    qnorm = norm(query)
    hits = []
    for row in rows:
        terms = row.pop("terms")
        embedding = row.pop("vector")
        dot = sum(v * terms[t] * weights[t] ** 2 for t, v in query.items() if t in terms)
        score = dot / (qnorm * norm(terms))
        if vector is not None:
            similarity = sum(x * y for x, y in zip(vector, embedding, strict=True))
            if similarity < 0.45 and not score:
                continue
            score = 0.45 * score + 0.55 * similarity
        if score > 0:
            hits.append(dict(row, score=round(score, 6)))
    return sorted(hits, key=lambda hit: -hit["score"])[:limit]
