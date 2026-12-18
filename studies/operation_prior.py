"""A structural prior from unrelated package syntax. No test outcomes or corrected programs."""
import ast,sys,sysconfig,warnings
from collections import Counter
from forma.operations import context,holes,operation,FAMILIES,lexicon
from forma.paths import *
from .horizon_sources import ROOT
PRIOR=ROOT/"operation-prior.json"
PACKAGES=("jinja2","networkx","numpy","pygments","jax","pydantic","fontTools","rich","mpmath","anyio","pip","setuptools")
def samples():
    root=Path(sysconfig.get_paths()["purelib"])
    for package in PACKAGES:
        for path in sorted((root/package).rglob("*.py")):
            if path.stat().st_size>500000 or "test" in path.stem.lower():continue
            try:t=ast.parse(path.read_bytes())
            except (SyntaxError,UnicodeError,ValueError):continue
            for f in ast.walk(t):
                if not isinstance(f,ast.FunctionDef) or len(list(ast.walk(f)))>100:continue
                for n,k in holes(f):
                    op=operation(n,k)
                    if op in FAMILIES[k]:yield k,op,context(f,n,k)


if __name__=="__main__":
    warnings.simplefilter("ignore")
    index=lexicon(samples())
    print(len(index),{k:index[k]["*"] for k in FAMILIES})
    seal(PRIOR,dict(index=index,packages=PACKAGES,source=sha(__file__)))
