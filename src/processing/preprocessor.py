import csv
import json
import re
from datetime import date, datetime
from decimal import Decimal

FORMATS = {".md", ".txt", ".pdf", ".csv", ".xlsx", ".docx"}
FIELDS = {
    "invoice_number": "invoice (?:number|no[.]?|#)",
    "document_type": "document type",
    "vendor": "vendor|supplier",
    "currency": "currency",
    "tax_year": "tax year",
    "invoice_date": "invoice date",
    "due_date": "due date",
    "total": "grand total|total|amount due",
    "tax": "tax|sales tax",
    "account": "account|account code",
    "entity": "entity|company",
    "period": "period|fiscal period",
    "status": "status|payment status",
}


def metadata(values):
    if not isinstance(values, dict):
        raise ValueError("Expected a metadata object")
    result = {}
    for key, value in values.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", key) or type(value) not in (str, int):
            raise ValueError(f"Use snake_case keys and string or integer values: {key}")
        value = str(value).strip()
        if not value:
            raise ValueError(f"Empty metadata: {key}")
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


def records(rows, label):
    header = next(rows, ())
    for number, row in enumerate(rows, 2):
        lines = []
        for i, value in enumerate(row):
            if value is None or value == "":
                continue
            if isinstance(value, datetime) and value.time() == datetime.min.time():
                value = value.date()
            name = header[i] if i < len(header) else None
            lines.append(f"{name or f'Column {i+1}'}: {value}")
        if lines:
            yield f"{label} row {number}", "\n".join(lines)


def sections(path):
    ext = path.suffix.lower()
    if ext == ".pdf":
        from pypdf import PdfReader
        for i, page in enumerate(PdfReader(path).pages, 1):
            text = page.extract_text()
            if not text.strip():
                raise ValueError(f"{path.name} page {i} needs OCR or blank page removal")
            yield f"page {i}", text
    elif ext == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            yield from records(csv.reader(stream), "CSV")
    elif ext == ".xlsx":
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            for sheet in book:
                yield from records(sheet.values, sheet.title)
        finally:
            book.close()
    elif ext == ".docx":
        from docx import Document
        doc = Document(path)
        yield "body", "\n".join(p.text for p in doc.paragraphs)
        for i, table in enumerate(doc.tables, 1):
            yield from records(([c.text for c in row.cells] for row in table.rows), f"table {i}")
    else:
        yield "body", path.read_text(encoding="utf-8-sig")


def read(path):
    sidecar = path.with_name(path.name + ".json")
    extra = metadata(json.loads(sidecar.read_text(encoding="utf8"))) if sidecar.exists() else {}
    for location, text in sections(path):
        if text.strip():
            yield location, text, extract(text) | extra
