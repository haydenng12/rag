from src.domains.accounting.validator import metadata


def validate(question, filters, limit):
    if not question.strip() or not 1 <= limit <= 20:
        raise ValueError("Supply a question and a limit between 1 and 20")
    return metadata(filters)


def matching_ids(rows, query):
    # Explicit alphanumeric identifiers must match even in semantic mode.
    ids = {t for t in query if any(c.isdigit() for c in t) and any(c.isalpha() for c in t)}
    if ids:
        rows = [row for row in rows if ids.intersection(row["terms"])]
    return rows
