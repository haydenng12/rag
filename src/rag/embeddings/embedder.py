import math
from collections import Counter

import httpx

from src.processing.normalization.tokenizer import tokens


def sparse(text):
    return {term: 1 + math.log(n) for term, n in Counter(tokens(text)).items()}


def dense(config, texts):
    if config["embedding"] == "sparse":
        return [None] * len(texts)
    response = httpx.post(config["ollama_url"] + "/api/embed", timeout=120,
                          json={"model": config["embedding"], "input": texts, "truncate": False})
    response.raise_for_status()
    vectors = []
    for vector in response.json()["embeddings"]:
        norm = math.hypot(*vector)
        if not norm or not math.isfinite(norm):
            raise ValueError("Invalid embedding")
        vectors.append([x / norm for x in vector])
    return vectors
