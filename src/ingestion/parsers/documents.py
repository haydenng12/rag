import csv
from datetime import datetime

FORMATS = {".md", ".txt", ".pdf", ".csv", ".xlsx", ".docx"}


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
