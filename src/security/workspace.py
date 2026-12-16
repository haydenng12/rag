import re


def index_path(root, workspace):
    """Restrict paths to one index name. Caller remains responsible for access."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", workspace):
        raise ValueError("Invalid workspace")
    path = root / (workspace + ".sqlite3")
    if path.is_symlink():
        raise ValueError("Index symlinks are unsupported")
    return path
