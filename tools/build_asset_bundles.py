"""Package the retained local research assets without including live histories."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

from artifacts import ROOT, digest


def files(*paths):
    for name in paths:
        path = ROOT / name
        if path.is_file():
            yield path
        elif path.is_dir():
            for entry in path.rglob("*"):
                if entry.is_file() and not entry.is_symlink() and "__pycache__" not in entry.parts:
                    yield entry


def package(name, entries):
    target = ROOT / "artifacts" / name
    unique = sorted(set(entries))
    if not unique:
        raise ValueError(f"No inputs for {name}")
    target.parent.mkdir(exist_ok=True)
    if target.exists():
        raise FileExistsError(target)
    rows = []
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for path in unique:
            relative = path.relative_to(ROOT).as_posix()
            rows.append(dict(path=relative, bytes=path.stat().st_size, sha256=digest(path)))
            compression = zipfile.ZIP_STORED if path.suffix in {".npz", ".pt", ".zip", ".gz"} else zipfile.ZIP_DEFLATED
            archive.write(path, relative, compress_type=compression)
    result = dict(name=name, bytes=target.stat().st_size, sha256=digest(target), files=rows)
    print(f"{name}: {len(rows)} files, {result['bytes'] / 2**20:.1f} MiB", flush=True)
    return result


def main():
    architecture = "research/architecture"
    coding = files(
        f"{architecture}/intent/relations/encoder",
        f"{architecture}/intent/independent/raw",
        f"{architecture}/intent/independent/vendor/wasmtime",
        f"{architecture}/intent/independent/vendor/wasmtime-51.0.0.dist-info",
        f"{architecture}/whole/ch4/raw",
    )
    learning = (
        path for path in files("state")
        if path.relative_to(ROOT).parts[1] != "histories"
        and path.suffix in {".pt", ".npz", ".safetensors", ".json"}
    )
    migration = list(files(
        "migration/rb1/repos", "migration/rb1/deps", "migration/cp1/rec",
        "migration/tsmeasure/tools/node_modules", "migration/e2e/cache",
        "migration/e2e/runtime/rt4/librtlib.rlib",
    ))
    for directory in ("t4/ty1/out/rust", "t3/ty1/out/rust"):
        migration.extend(files(*(p.relative_to(ROOT) for p in (ROOT / "migration" / directory).glob("*.exe"))))
    result = [
        package("coding-runtime.zip", coding),
        package("learning-checkpoints.zip", learning),
        package("migration-inputs.zip", migration),
    ]
    (ROOT / "artifact-manifest.json").write_text(json.dumps({"bundles": result}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
