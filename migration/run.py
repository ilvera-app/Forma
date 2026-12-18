"""Entry point for the historical JavaScript/TypeScript to Rust migration."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "e2e"


def configuration():
    return dict(os.environ, FORMA_MIGRATION_ROOT=ROOT.as_posix(), OMP_NUM_THREADS="2")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", nargs="?", help="Frozen npm library name or all")
    parser.add_argument("--verify-inputs", action="store_true", help="Verify source and recorded data hashes")
    args = parser.parse_args()
    libraries = json.loads((ROOT / "rb1/libs.json").read_bytes())["libs"]
    names = [entry["name"] for entry in libraries]
    env = configuration()
    if args.verify_inputs:
        selected = names if args.library in (None, "all") else [args.library]
        for name in selected:
            if name not in names:
                parser.error(f"Unknown library: {name}")
            result = subprocess.run(
                ["node", str(ENGINE / "js/recinfo.mjs"), name],
                cwd=ENGINE, env=env, capture_output=True, text=True, check=True,
            )
            evidence = json.loads(result.stdout)
            if not evidence["lock"]["ok"]:
                raise SystemExit(f"{name}: {evidence['lock']}")
            print(f"{name}: {sum(evidence['counts'].values())} recorded calls verified")
        return
    if args.library is None:
        print("\n".join(names))
        return
    if args.library not in names + ["all"]:
        parser.error(f"Unknown library: {args.library}")
    for folder in ("out", "cache", "tmp", "training"):
        (ENGINE / folder).mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-B", "mind.py", args.library], cwd=ENGINE, env=env, check=True)
    if args.library == "all":
        subprocess.run([sys.executable, "-B", "summarize.py"], cwd=ENGINE, env=env, check=True)


if __name__ == "__main__":
    main()
