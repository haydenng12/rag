"""Read digital PDF grids and report pages that need human review."""
from dataclasses import dataclass
from itertools import chain

from .section import Section


@dataclass
class Page:
    number: int
    sections: list[Section]
    problems: list[str]
    images: int


def box(rect):
    return [round(float(v), 3) for v in rect]


def inside(char, rect):
    left, top, right, bottom = rect
    return (left <= (char["x0"] + char["x1"]) / 2 < right
            and top <= (char["top"] + char["bottom"]) / 2 < bottom)


def clean(value):
    return " ".join((value or "").split())


def table_rows(table, number, base, context):
    grid = table.extract()
    headers = [clean(v) for v in grid[0]]
    if any(cell is None for cell in chain.from_iterable(r.cells for r in table.rows)):
        raise ValueError("merged or irregular cells")
    if not all(headers) or any(not any(c.isalpha() for c in h) for h in headers):
        raise ValueError("missing or ambiguous column headers")
    if len({h.casefold() for h in headers}) != len(headers):
        raise ValueError("duplicate column headers")
    for physical, (row, values) in enumerate(zip(table.rows[1:], grid[1:], strict=True), 2):
        values = [clean(value) for value in values]
        if not any(values):
            continue
        text = "\n".join(f"{h}: {v}" for h, v in zip(headers, values, strict=True) if v)
        provenance = dict(base, kind="table_row", table=number, row=physical,
                          bbox=box(row.bbox), header_bbox=box(table.rows[0].bbox),
                          cells=[dict(header=h, bbox=box(rect), empty=not value)
                                 for h, rect, value in zip(headers, row.cells, values, strict=True)])
        location = f"page {base['page']} table {number} row {physical}"
        yield Section(location, text, provenance, context)


def parse_page(page):
    number = page.page_number
    base = dict(page=number, page_bbox=box(page.bbox), method="pdfplumber")
    result = Page(number, [], [], len(page.images))
    if not any(char["text"].strip() for char in page.chars):
        result.problems.append("needs OCR" if page.images else "needs OCR or blank page removal")
        return result
    # A digital page number or letterhead can mask a scanned body.
    if any(img["width"] * img["height"] >= 0.20 * page.width * page.height for img in page.images):
        result.problems.append("large raster alongside text, check OCR coverage")
    tables = [table for table in page.find_tables()
              if len(table.rows) >= 2 and len(table.columns) >= 2]
    prose = page.filter(lambda obj: obj["object_type"] != "char" or
                        not any(inside(obj, table.bbox) for table in tables))
    text = prose.extract_text().strip()
    if text:
        result.sections.append(Section(f"page {number}", text, dict(base, kind="prose")))
    for i, table in enumerate(tables, 1):
        try:
            rows = list(table_rows(table, i, base, text))
            if not rows:
                raise ValueError("no data rows")
            result.sections.extend(rows)
        except ValueError as error:
            result.problems.append(f"table {i} requires review ({error})")
    if not result.sections and not result.problems:
        result.problems.append("no readable content")
    return result


def pages(path):
    import pdfplumber
    from pdfplumber.utils.exceptions import PdfminerException

    try:
        with pdfplumber.open(path) as pdf:
            if not pdf.pages:
                raise ValueError(f"{path.name} has no readable PDF pages")
            for page in pdf.pages:
                try:
                    yield parse_page(page)
                finally:
                    page.close()
    except PdfminerException as error:
        raise ValueError(f"{path.name} cannot be parsed, check encryption or corruption") from error


def inspect_pdf(path):
    """Report page readiness without returning the document text or writing an index."""
    reports = [dict(page=p.number, images=p.images, problems=p.problems,
                    table_rows=sum(s.provenance["kind"] == "table_row" for s in p.sections),
                    sections=len(p.sections)) for p in pages(path)]
    return {"ready": not any(p["problems"] for p in reports), "pages": reports}


def sections(path):
    for page in pages(path):
        if page.problems:
            raise ValueError(f"{path.name} page {page.number} " + ", ".join(page.problems))
        yield from page.sections
