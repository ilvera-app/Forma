"""Exercise actual unified patches and inverses on local test copies only."""
from types import SimpleNamespace
import sys,tempfile
from pathlib import Path
from forma.effects import changes
from forma.paths import STATE,HOME,seal,component_name,require,sha,key
from forma.project import Project
from .whole_checks import roundtrip


def check(label):
    one={"keep.txt":"consistent\n"}
    examples=[("ordinary","orange\napple\n","orange\ntree\n"),
        ("line end","fruit","fruit\n"),("strip","fresh\n","fresh"),
        ("no end","missing","new"),("created",None,"added\n"),
        ("removed","deleted\n",None),("blank",None,""),("escaped","a\n\n",""),
        ("add",None,"new def\n    return 3"),("unchanged prefix","same\nbits","same\nnext"),
        ("windows","first\r\nsecond\r\n","first\r\nother\r\n"),("unicode","one\n","café\n"),
        ("space name",None,"two words\n")]
    report=[]
    for i,(tag,u,v)in enumerate(examples):
        path="folder/with space.txt"if tag=="space name"else "folder/part.txt"
        def item(x):
            return Project.from_text("fixture",one if x is None else {**one,path:x})
        p,q=item(u),item(v)
        patch=SimpleNamespace(files={"proposal.patch":changes(p,q).encode(),"inverse.patch":changes(q,p).encode()})
        with tempfile.TemporaryDirectory(dir=STATE)as t:
            response=roundtrip(p,q,patch,Path(t)/"test")
        if not response["ok"]:print(tag,response["details"])
        report.append(dict(test=tag,ok=response["ok"],trace=response))
    print(sum(a["ok"]for a in report),len(report),seal(HOME/"results"/"sessions"/(component_name(label)+".json"),
               dict(rows=report,writer=sha(HOME/"forma/effects.py"),checker=sha(__file__))))
    require(all(v["ok"]for v in report),"Failed to reconstruct a source")


if __name__=="__main__":check(sys.argv[1])
