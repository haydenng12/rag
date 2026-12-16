import json

from src.ingestion.parsers.documents import FORMATS, sections
from src.processing.extraction.metadata import enrich


def documents(folder):
    folder = folder.resolve(strict=True)
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in FORMATS:
            continue
        sidecar = path.with_name(path.name + ".json")
        if path.is_symlink() or sidecar.is_symlink():
            raise ValueError("Symlinks are unsupported")
        extra = json.loads(sidecar.read_text(encoding="utf8")) if sidecar.exists() else {}
        yield path.relative_to(folder).as_posix(), read(path, extra)


def read(path, extra):
    for section in sections(path):
        if section.text.strip():
            yield section, enrich(section.text, extra, context=section.context)
