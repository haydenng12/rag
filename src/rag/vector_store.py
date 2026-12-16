import json
import re
import sqlite3
from contextlib import closing


class Store:
    """One SQLite file per workspace. Readers see a consistent snapshot."""

    def __init__(self, root, workspace):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", workspace):
            raise ValueError("Invalid workspace")
        root.mkdir(parents=True, exist_ok=True)
        self.path = root / (workspace + ".sqlite3")

    def replace(self, model, rows):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS chunks (model TEXT, payload TEXT)")
            db.execute("DELETE FROM chunks")
            db.executemany("INSERT INTO chunks VALUES (?,?)",
                           ((model, json.dumps(row, allow_nan=False)) for row in rows))

    def select(self, model, filters):
        if not self.path.exists():
            raise ValueError("Index this workspace first")
        with closing(sqlite3.connect(self.path)) as db:
            for version, payload in db.execute("SELECT model,payload FROM chunks"):
                if version != model:
                    raise ValueError("Embedding model changed. Reindex first.")
                row = json.loads(payload)
                if all(row["metadata"].get(k, "").casefold() == v.casefold()
                       for k, v in filters.items()):
                    yield row
