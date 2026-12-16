import json


def parse(raw, hits):
    result = json.loads(raw)
    answer, ids = result["answer"], result["citations"]
    if not isinstance(answer, str) or not isinstance(ids, list):
        raise ValueError("Invalid answer schema")
    if not answer.strip() or not ids:
        return insufficient()
    if any(type(i) is not int or not 1 <= i <= len(hits) for i in ids):
        raise ValueError("Citation outside retrieved evidence")
    return dict(answer=answer, sources=[dict(id=i, **hits[i-1]) for i in dict.fromkeys(ids)])


def insufficient():
    return dict(answer="Insufficient evidence.", sources=[])
