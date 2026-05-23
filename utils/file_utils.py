"""AI Judge System — File Utils"""
import hashlib, os, time
from pathlib import Path
from typing import Optional

def compute_hash(data: bytes, algorithm: str = "sha256") -> str:
    h = hashlib.new(algorithm)
    h.update(data)
    return h.hexdigest()

def compute_file_hash(path: str) -> str:
    with open(path, "rb") as f:
        return compute_hash(f.read())

def safe_filename(name: str) -> str:
    import re
    return re.sub(r'[^\w\-.]', '_', name)[:200]

def ensure_dir(path: str) -> str:
    os.makedirs(path, exist_ok=True)
    return path

def get_file_info(path: str) -> dict:
    p = Path(path)
    if not p.exists():
        return {"exists": False}
    stat = p.stat()
    return {
        "exists": True, "size_bytes": stat.st_size,
        "created": stat.st_ctime, "modified": stat.st_mtime,
        "extension": p.suffix, "name": p.name,
    }

def human_size(size_bytes: int) -> str:
    for unit in ['B','KB','MB','GB','TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"
