"""Opt-in WASI project context. Never import target code or dependencies into the host."""
from . import field_lab
from .field_lab import modules,roots
from forma.paths import STATE,sha,read,require
import contextlib,zipfile,functools,threading
DIR=STATE/"inquest-v1/deps"
def hashes():return {f.name:sha(f)for f in DIR.glob("*.whl")}
@functools.lru_cache(maxsize=1)
def extras():
    result={}
    for f in sorted(DIR.glob("*.whl")):
        with zipfile.ZipFile(f)as z:
            for name in z.namelist():
                if name.endswith(".py")and not any(x.startswith("test")for x in name.split("/")):
                    result[name]=z.read(name).decode("utf8")
    return result
_lock=threading.RLock()
@contextlib.contextmanager
def context():
    # Use within a dedicated worker process. Restore the original bundle after each trial.
    with _lock:
        base=field_lab.bundle
        deps=field_lab.deps
        def augmented(files,names):
            mapping=modules(files)
            included=set(names)
            import re
            while True:
                more={m for k,(p,_)in mapping.items()if k.split(".")[0]in included
                      for m in re.findall(r"(?m)^\s*(?:from|import)\s+([A-Za-z_]\w*)",files[p])if m in roots(mapping)}
                if not more-included:break
                included.update(more)
            return base(files,included)
        field_lab.deps=lambda:deps()|extras()
        field_lab.bundle=augmented
        try:yield
        finally:
            field_lab.bundle=base
            field_lab.deps=deps
