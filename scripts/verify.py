"""Verify this checkout in a disposable Python 3.12 virtual environment."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import venv


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheelhouse", type=Path, help="Install offline from this folder")
    parser.add_argument("--heldout", action="store_true", help="Also replay the frozen final split")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 12):
        parser.error("Use Python 3.12 for CI parity")
    with TemporaryDirectory(prefix="rag-check-") as tmp:
        venv.create(tmp, with_pip=True)
        python = Path(tmp) / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        env = os.environ.copy()
        for key in ("PYTHONPATH", "PYTHONHOME", "PIP_TARGET", "PIP_PREFIX", "PIP_USER",
                    "OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
            env.pop(key, None)
        env.update(PYTHONNOUSERSITE="1", PYTHONUTF8="1", PIP_DISABLE_PIP_VERSION_CHECK="1",
                   RAG_DB=str(Path(tmp) / "indexes"), VIRTUAL_ENV=tmp)
        env["PATH"] = str(python.parent) + os.pathsep + env.get("PATH", "")

        def run(*command, capture=False):
            print("Running", *command, flush=True)
            return subprocess.run([python, "-m", *command], env=env, cwd=ROOT, check=True,
                                  stdout=subprocess.PIPE if capture else None).stdout

        source = ["--no-index", "--find-links", str(args.wheelhouse.resolve())] if args.wheelhouse else []
        run("pip", "install", *source, "-r", "requirements.txt", "-c", "constraints-ci.txt")
        run("pip", "check")
        run("pip", "freeze")
        run("scripts.check_context")
        run("unittest", "discover", "-s", "tests", "-v")
        if args.heldout:
            result = run("evaluation.benchmarks.challenge", "--split", "heldout", capture=True)
            expected = (ROOT / "evaluation/reports/heldout.json").read_text(encoding="utf8")
            if json.loads(result) != json.loads(expected):
                raise SystemExit("Held-out replay differs from the stored report")
            print("Held-out replay matched.")


if __name__ == "__main__":
    main()
