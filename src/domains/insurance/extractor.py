import re


def extract(text):
    """Only explicitly labeled policy identifiers qualify."""
    match = re.search(r"^[ \t]*policy (?:number|id)[ \t]*:[ \t]*(.+)$", text, re.I | re.M)
    if match and match[1].strip():
        return {"policy_id": match[1].strip(), "document_type": "policy"}
    return {}
