"""Remove one derived index only after explicit workspace confirmation."""
import argparse
import os
from pathlib import Path

from src.storage.vector_store import Store


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("workspace")
    parser.add_argument("--confirm")
    args = parser.parse_args()
    store = Store(Path(os.getenv("RAG_DB", "data/vectordb")), args.workspace)
    if args.confirm != args.workspace:
        parser.error(f"To remove {store.path}, repeat with --confirm {args.workspace}")
    store.path.unlink()


if __name__ == "__main__":
    main()
