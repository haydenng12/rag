"""Evaluate physical rows and labeled cells against known PDF drawing inputs."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader

from evaluation.datasets.invoice_pdf import HEADERS, ITEMS, SECOND, invoice
from src.ingestion.parsers.pdf import sections


def evaluate():
    with TemporaryDirectory() as folder:
        path = Path(folder) / "sample.pdf"
        invoice(path)
        with path.open("rb") as stream:
            flat = [page.extract_text().splitlines() for page in PdfReader(stream).pages]
        result = [s for s in sections(path) if s.provenance["kind"] == "table_row"]

    actual = {(s.provenance["page"], s.provenance["table"], s.provenance["row"]): s
              for s in result}
    counts = dict(expected_rows=len(ITEMS) + len(SECOND), extracted_rows=len(result),
                  exact_rows=0, expected_cells=(len(ITEMS) + len(SECOND)) * len(HEADERS),
                  header_matches=0, cell_matches=0, flat_rows_on_one_line=0)
    errors = []
    for page, rows in enumerate((ITEMS, SECOND), 1):
        for physical, values in enumerate(rows, 2):
            key = (page, 1, physical)
            section = actual.pop(key, None)
            expected = [" ".join(v.split()) for v in values]
            flat_line = " ".join(v for v in expected if v)
            counts["flat_rows_on_one_line"] += flat_line in flat[page - 1]
            if section is None:
                errors.append({"missing": key})
                continue
            cells = section.provenance["cells"]
            labels = [c["header"] for c in cells]
            observed = dict(line.split(": ", 1) for line in section.text.splitlines())
            good = len(labels) == len(HEADERS)
            for i, (header, value) in enumerate(zip(HEADERS, expected, strict=True)):
                correct_label = i < len(labels) and labels[i] == header
                correct = (correct_label and cells[i]["empty"] == (not value)
                           and observed.get(header, "") == value)
                counts["header_matches"] += correct_label
                counts["cell_matches"] += correct
                good &= correct
            counts["exact_rows"] += good
            if not good:
                errors.append({"mismatch": key})
    errors.extend({"unexpected": key} for key in actual)
    return {"counts": counts, "errors": errors}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
