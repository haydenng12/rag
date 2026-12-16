import re

from .schema import FIELDS
from .validator import metadata


def extract(text):
    result = {}
    for key, pattern in FIELDS.items():
        matches = re.findall(rf"^[ \t]*(?:{pattern})[ \t]*:[ \t]*(.+)$", text, re.I | re.M)
        if key == "invoice_number" and len({v.strip() for v in matches}) > 1:
            return {}  # Multiple invoices cannot safely share page-level attributes.
        if matches:
            try:
                result.update(metadata({key: matches[0]}))
            except ValueError:
                continue  # Preserve unsupported formats in the raw evidence.
    if "invoice_number" in result:
        result.setdefault("document_type", "invoice")
    return result
