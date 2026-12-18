"""Small, explicit interface to the existing research archive."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import tempfile

HOME = Path(__file__).resolve().parents[1]
ARCH = HOME / "research" / "architecture"
WHOLE = ARCH / "whole"
INTENT = ARCH / "intent"
HUMAN = INTENT / "independent"
STUDY = WHOLE / "ch4"
STATE = Path(os.environ.get("FORMA_STATE_DIR", str(HOME / "state"))).resolve()
MODELS = HOME / "models"


def require(condition, why, error=ValueError):
    if not condition:
        raise error(why)


def canonical(x):
    return json.dumps(x, separators=(",", ":"), sort_keys=True, ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def key(x):
    return digest(canonical(x))


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def atomic(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, suffix=".partial") as f:
        try:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            Path(f.name).unlink(missing_ok=True)
            raise
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def save(path, data):
    atomic(path, json.dumps(data, ensure_ascii=True, indent=2, allow_nan=False, sort_keys=True).encode()+b"\n")


def seal(path, value):
    path = Path(path)
    blob = canonical(value)
    if path.exists():
        # Compare the exact wire form. JSON sequences may start as Python tuples,
        # while truth values must never become interchangeable with integers.
        require(path.read_bytes() == blob, f"Preserve the earlier version of {path.name}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(blob)
    return sha(path)


def component_name(name):
    import re
    require(isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,80}", name),
            "Use a simple name")
    return name
