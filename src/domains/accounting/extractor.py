import re

from .schema import FIELDS
from .validator import metadata


def extract(text):
    result = {}
    for key, pattern in FIELDS.items():
        match = re.search(rf"^[ \t]*(?:{pattern})[ \t]*:[ \t]*(.+)$", text, re.I | re.M)
        if match:
            try:
                result.update(metadata({key: match[1]}))
            except ValueError:
                continue  # Preserve unsupported formats in the raw evidence.
    if "invoice_number" in result:
        result.setdefault("document_type", "invoice")
    return result
