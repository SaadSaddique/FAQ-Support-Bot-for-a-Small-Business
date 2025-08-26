import shutil
from pathlib import Path
from typing import Iterable, Tuple

def rm_tree(path: Path):
    """Delete a directory if present, then recreate it (empty)."""
    if path.exists():
        shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)

def clear_and_copy_uploads(dest_dir: Path, files: Iterable[Tuple[str, bytes]]):
    """
    Wipe the uploads directory and write provided files.
    files: iterable of (filename, file_bytes)
    """
    rm_tree(dest_dir)
    for name, data in files:
        p = dest_dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "wb") as f:
            f.write(data)
