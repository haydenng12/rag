from src.querying.filtering.constraints import matching_ids, validate
from src.rag.embeddings.embedder import dense, sparse
from src.rag.fusion.scoring import rank


def retrieve(store, config, question, filters, limit=5):
    constraints = validate(question, filters, limit)
    query = sparse(question)
    rows = matching_ids(list(store.select(config["embedding"], constraints)), query)
    if not rows:
        return []
    vector, = dense(config, [question])
    return rank(rows, query, vector, limit)
