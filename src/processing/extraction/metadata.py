from src.domains.accounting.extractor import extract as invoice_fields
from src.domains.accounting.validator import metadata
from src.domains.insurance.extractor import extract as policy_fields


def enrich(text, overrides, *, context=""):
    # Never attach invoice-wide balances or tax amounts to an individual item.
    inherited = {}
    local = policy_fields(text) | invoice_fields(text)
    if context:
        fields = policy_fields(context) | invoice_fields(context)
        inherited = {k: v for k, v in fields.items() if k not in {"total", "tax"}}
        for key in ("invoice_number", "policy_id"):
            if key in local and key in inherited and local[key] != inherited[key]:
                inherited = {}
                break
    return inherited | local | metadata(overrides)
