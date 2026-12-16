from src.domains.accounting.extractor import extract as invoice_fields
from src.domains.accounting.validator import metadata
from src.domains.insurance.extractor import extract as policy_fields


def enrich(text, overrides):
    return policy_fields(text) | invoice_fields(text) | metadata(overrides)
