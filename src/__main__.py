import argparse
import json
import os
from pathlib import Path

import httpx
import yaml

from src.ingestion.parsers.pdf import inspect_pdf
from src.observability.logging_config import configure
from src.inference.inference_engine import ask
from src.rag.indexing.indexer import index
from src.storage.vector_store import Store


def main(argv=None):
    parser = argparse.ArgumentParser(description="Local document search and cited answers")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("index", help="Replace a workspace from a complete folder")
    build.add_argument("workspace")
    build.add_argument("folder", type=Path)
    inspect = commands.add_parser("inspect-pdf", help="Check layout and OCR readiness")
    inspect.add_argument("file", type=Path)
    query = commands.add_parser("ask")
    query.add_argument("workspace")
    query.add_argument("question")
    query.add_argument("--where", action="append", default=[], metavar="KEY=VALUE")
    query.add_argument("--limit", type=int, default=5)
    query.add_argument("--provider", choices=["extractive", "local", "gpt", "claude"])
    args = parser.parse_args(argv)
    configure()
    config = yaml.safe_load(Path("config/model_config.yaml").read_text())
    try:
        if args.command == "inspect-pdf":
            print(json.dumps(inspect_pdf(args.file), indent=2))
            return
        store = Store(Path(os.getenv("RAG_DB", "data/vectordb")), args.workspace)
        if args.command == "index":
            result = index(args.folder, store, config)
        else:
            if args.provider:
                config["provider"] = args.provider
            filters = dict(pair.split("=", 1) for pair in args.where)
            if len(filters) != len(args.where):
                raise ValueError("Duplicate filter")
            result = ask(store, config, args.question, filters, args.limit)
    except (KeyError, ValueError, OSError, httpx.HTTPError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
