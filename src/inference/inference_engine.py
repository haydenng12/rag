from src.core.models.model_factory import create
from src.prompts.chain import generate
from src.rag.retrieval.retriever import retrieve
from src.verification.response_parser import insufficient, parse


def ask(store, config, question, filters, limit=5):
    hits = retrieve(store, config, question, filters, limit)
    if not hits:
        return insufficient()
    model = create(config)
    if model is None:
        return dict(answer="Matching excerpts", sources=[
            dict(id=i, **hit) for i, hit in enumerate(hits, 1)])
    return parse(generate(model, question, hits), hits)
