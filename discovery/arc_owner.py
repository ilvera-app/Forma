"""Download data only. Keep the public test answers out of the solver process."""
import urllib.request,zipfile,io,json,sys
from forma.paths import *
D=STATE/"possible"/"arc"
R=HOME/"results"/"possible"/"arc"
def fetch():
    f=D/"corpus.zip"
    if not f.exists():
        with urllib.request.urlopen("https://codeload.github.com/fchollet/ARC-AGI/zip/refs/heads/master",timeout=60)as resp:
            blob=resp.read(30000000)
        atomic(f,blob)
    visible={}
    labels={}
    with zipfile.ZipFile(f)as z:
        for path in sorted(z.namelist()):
            if "/data/evaluation/"not in path or not path.endswith(".json"):continue
            t=json.loads(z.read(path))
            name=Path(path).stem
            visible[name]=dict(train=t["train"],queries=[o["input"]for o in t["test"]])
            labels[name]=[o["output"]for o in t["test"]]
    require(len(visible)==400,"wrong cohort")
    seal(D/"visible.json",visible)
    seal(D/"labels.json",labels)
    seal(R/"data.json",dict(n=len(visible),answers=key(labels),visible=key(visible),archive=sha(f)))
    print(len(visible),sum(map(len,labels.values())))
if __name__=="__main__":fetch()
