"""Run installed, pinned controls, diverting writes to a disposable directory."""
from pathlib import Path
import json, sys, tempfile, subprocess, shutil

D = Path(__file__).resolve().parent
I = D.parent


def run():
    assert __debug__
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        sys.path.insert(0, str(I / "check"))
        import verify
        for line in (verify.D / "inputs.sha256").read_text().splitlines():
            sha, name = line.split()
            assert verify.digest(verify.D / name) == sha
        verify.crossed()
        verify.corrections()
        verify.separation()
        verify.values()
        assert verify.stats == json.loads((verify.D / "checks.json").read_text())["assisted_checks"]
        print("Assisted", verify.stats, flush=True)
        py = I.parent / "perception/transfer/env/Scripts/python.exe"
        subprocess.run([py, "-B", "-c",
                        "import sys, pathlib, continuity; continuity.D=pathlib.Path(sys.argv[1]); continuity.run()",
                        td], cwd=I / "repair", check=True)
        after = json.loads((tmp / "continuity.json").read_bytes())
        assert after == json.loads((I / "repair/continuity.json").read_bytes())
        # A temporary sibling preserves every original relative input path.
        with tempfile.TemporaryDirectory(dir=I) as out:
            copy = Path(out)/'regressions.py'
            shutil.copyfile(I/'closure/regressions.py',copy)
            subprocess.run([sys.executable, '-B', str(copy)], check=True)
            previous = json.loads((Path(out)/'regressions.json').read_bytes())
        result = dict(assisted=dict(verify.stats), chapter2=after["scores"], **previous)
        path=D/"controls.json"
        if path.exists():
            assert json.loads(path.read_bytes())==result
        else:
            path.write_text(json.dumps(result, indent=2)+"\n")

if __name__ == "__main__":
    run()
