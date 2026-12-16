"""Check local context links and handoff continuity without orchestrating stages."""
import re
from pathlib import Path


def check(root):
    errors = []
    router = (root / "CONTEXT.md").read_text(encoding="utf8")
    stages = sorted((root / "workflow").glob("[0-9][0-9]_*"))
    if not stages:
        return ["No stages found"]
    previous = None
    for stage in stages:
        path = stage.relative_to(root).as_posix()
        if f"{path}/CONTEXT.md" not in router:
            errors.append(f"Missing route for {path}")
        contract = stage / "CONTEXT.md"
        text = contract.read_text(encoding="utf8") if contract.exists() else ""
        required = ["## Inputs", "## Process", "## Outputs", "3 · reference",
                    "4 · working", f"{path}/references/rules.md", f"{path}/output/RUN.md"]
        if previous:
            required.append(previous.relative_to(root).as_posix() + "/output/RUN.md")
        for token in required:
            if token not in text:
                errors.append(f"{path} missing {token}")
        if not (stage / "references/rules.md").is_file():
            errors.append(f"{path} missing rules")
        for item in (stage / "output").glob("*.md"):
            if previous and not (previous / "output" / item.name).is_file():
                errors.append(f"Missing upstream input for {item}")
        previous = stage
    for page in root.rglob("*.md"):
        relative = page.relative_to(root)
        if relative.parts[0] not in {"workflow", "docs", "src"} and len(relative.parts) > 1:
            continue
        for link in re.findall(r"\]\(([^)#]+)", page.read_text(encoding="utf8")):
            if "://" not in link and not (page.parent / link).exists():
                errors.append(f"{relative} links to missing {link}")
    return errors


if __name__ == "__main__":
    issues = check(Path.cwd())
    if issues:
        raise SystemExit("\n".join(issues))
    print("Context routes, contracts, links and upstream artifacts passed.")
