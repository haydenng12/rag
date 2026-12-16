from itertools import batched

from src.processing.chunking import chunks
from src.processing.preprocessor import FORMATS, read
from .embedder import dense, sparse


def index(folder, store, config):
    folder = folder.resolve(strict=True)
    rows = []
    files = 0
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in FORMATS:
            continue
        if path.is_symlink() or path.with_name(path.name + ".json").is_symlink():
            raise ValueError("Symlinks are unsupported")
        start = len(rows)
        source = path.relative_to(folder).as_posix()
        for location, text, meta in read(path):
            for part, chunk in enumerate(chunks(text), 1):
                content = " ".join([source, *meta.keys(), *meta.values(), chunk])
                rows.append(dict(source=source, location=location, part=part, text=chunk,
                                 metadata=meta, terms=sparse(content)))
        if start == len(rows):
            raise ValueError(f"No readable content in {source}")
        files += 1
    if not rows:
        raise ValueError("No supported documents. Index unchanged.")
    for batch in batched(rows, 32):
        vectors = dense(config, [r["text"] for r in batch])
        for row, vector in zip(batch, vectors, strict=True):
            row["vector"] = vector
    store.replace(config["embedding"], rows)
    return {"documents": files, "chunks": len(rows)}
