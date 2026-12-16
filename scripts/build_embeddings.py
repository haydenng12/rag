"""Run with python -m scripts.build_embeddings WORKSPACE FOLDER."""
import sys

from src.__main__ import main

if __name__ == "__main__":
    main(["index", *sys.argv[1:]])
