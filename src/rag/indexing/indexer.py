from itertools import batched

from src.processing.chunking.windows import chunks
from src.ingestion.connectors.folder import documents
from src.rag.embeddings.embedder import dense, sparse


def index(folder, store, config):
    rows = []
    files = 0
    for source, sections in documents(folder):
        start = len(rows)
        for section, meta in sections:
            for part, chunk in enumerate(chunks(section.text), 1):
                content = " ".join([source, *meta.keys(), *meta.values(), chunk])
                rows.append(dict(source=source, location=section.location, part=part, text=chunk,
                                 metadata=meta, terms=sparse(content)))
                if section.provenance:
                    rows[-1]["provenance"] = section.provenance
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
