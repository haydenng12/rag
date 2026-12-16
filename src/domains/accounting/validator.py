import re
from datetime import date
from decimal import Decimal

from src.domains.base.schema import fields


def metadata(values):
    result = {}
    for key, value in fields(values):
        if key in {"invoice_date", "due_date"}:
            value = date.fromisoformat(value).isoformat()
        elif key in {"total", "tax"}:
            if not re.fullmatch(r"-?\$?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?", value):
                raise ValueError(f"Invalid decimal: {key}")
            value = format(Decimal(value.replace("$", "").replace(",", "")), "f")
        elif key == "currency":
            value = value.upper()
            if not re.fullmatch("[A-Z]{3}", value):
                raise ValueError("Expected three-letter currency")
        result[key] = value
    return result
