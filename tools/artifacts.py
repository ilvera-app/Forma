"""Verify and restore the local, content-addressed asset bundles."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "artifact-manifest.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def installed(entry):
    path = ROOT / entry["path"]
    return path.is_file() and path.stat().st_size == entry["bytes"] and digest(path) == entry["sha256"]


def restore(bundle, specification):
    if digest(bundle) != specification["sha256"]:
        raise ValueError(f"Incorrect bundle: {bundle}")
    expected = {entry["path"]: entry for entry in specification["files"]}
    with zipfile.ZipFile(bundle) as archive:
        if set(archive.namelist()) != set(expected):
            raise ValueError("Bundle contents differ from the manifest")
        for name, entry in expected.items():
            path = (ROOT / name).resolve()
            if not path.is_relative_to(ROOT):
                raise ValueError(f"Unsafe manifest path: {name}")
            if installed(entry):
                continue
            if path.exists():
                raise ValueError(f"Different local file already exists: {name}")
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_name(path.name + ".partial")
            try:
                with archive.open(name) as source, temporary.open("wb") as target:
                    shutil.copyfileobj(source, target)
                if temporary.stat().st_size != entry["bytes"] or digest(temporary) != entry["sha256"]:
                    raise ValueError(f"Incorrect artifact: {name}")
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("verify", "restore"))
    parser.add_argument("--directory", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--bundle", action="append", help="Limit to named bundle; may repeat")
    args = parser.parse_args()
    bundles = json.loads(MANIFEST.read_bytes())["bundles"]
    for spec in bundles:
        if args.bundle and spec["name"] not in args.bundle:
            continue
        if args.command == "restore":
            restore(args.directory / spec["name"], spec)
        missing = [row["path"] for row in spec["files"] if not installed(row)]
        if missing:
            print("\n".join(missing[:20]))
            raise SystemExit(f"{spec['name']}: {len(missing)} files absent or changed")
        print(f"{spec['name']}: {len(spec['files'])} verified files")


if __name__ == "__main__":
    main()
