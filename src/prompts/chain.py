import json

from src.core.interfaces.base_llm import LLM
from .templates import SYSTEM


def generate(model: LLM, question, hits):
    evidence = [dict(id=i, text=h["text"], metadata=h["metadata"])
                for i, h in enumerate(hits, 1)]
    return model.generate(SYSTEM, json.dumps(dict(question=question, evidence=evidence)))
