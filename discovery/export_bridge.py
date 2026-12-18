"""Export the complete unfiltered maintenance outcomes and paired device uncertainty."""
from .regression import ROOT,DATA,load,read,sha,seal,require,FOLDER,DEST
from forma.paths import atomic
from collections import Counter
import numpy as np
from pathlib import Path
import io,zipfile,json

VERIFY='''"""Run with python verify.py from the extracted directory. Only the standard library is needed."""
import json,codecs
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec

def load_program(path):
    spec=spec_from_file_location("candidate",path)
    m=module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.predict

def check(folder):
    task=json.loads((folder/"test.json").read_text())
    w,b,y=task["proof"]
    prefix=bytes(task["alphabet"][a]for a in w)
    d=codecs.getincrementaldecoder(task["codec"])("replace")
    d.decode(prefix)
    real=int(chr(65533)in d.decode(bytes([b])))
    before=load_program(folder/"before.py")(w,b)
    after=load_program(folder/"after.py")(w,b)
    if not (before!=real==after==y):raise RuntimeError("Unexpected result "+str(folder))
    print(folder.name,prefix.hex(),hex(b),"before",before,"after",after,"reference",real)

if __name__=="__main__":
    root=Path(__file__).parent
    for case in sorted(root.glob("*/test.json")):check(case.parent)
'''
def main():
    intervals=[]
    for folder,arm,ref in [(DEST,"reuse","wide"),(DEST,"reuse","novote"),(FOLDER,"adaptive","table"),(FOLDER/"shift","adaptive","table")]:
        rows=read(folder/"scores.json")["ledger"]
        def scores(mode):
            s=Counter()
            for row in rows:
                if row.get("arm",row.get("method"))==mode and row.get("family")not in ("constant","blind"):
                    s[row["i"]]+=row["stats"]["correct"]
            return np.array([s[i]for i in sorted(s)])
        d=(scores(arm)-scores(ref))/(6 if arm=="reuse"else 9)
        means=d[np.random.default_rng(591).integers(len(d),size=(10000,len(d)))].mean(1)
        intervals.append(dict(folder=folder.name,arm=arm,control=ref,delta=float(d.mean()),interval=np.quantile(means,[.025,.975]).tolist()))
    seal(DEST/"paired.json",intervals)
    report=read(ROOT/"scores.json")
    files=read(ROOT/"lock.json")
    archive={"verify.py":VERIFY.encode(),"outcomes.json":json.dumps(report,indent=2).encode()}
    for row in report["ledger"]:
        if not row["stats"]["complete"]:continue
        rel=row["path"]
        require(sha(DATA/rel)==files[rel],"changed case")
        r=load(DATA/rel)
        name,i=rel.split("/")
        key=name+"-"+i[:2]
        case=dict(codec=name,alphabet=r["data"],proof=r["proof"],accepted_before=r["old"]["release"])
        archive[key+"/test.json"]=json.dumps(case,indent=2).encode()
        archive[key+"/before.py"]=r["old"]["program"].encode()
        archive[key+"/after.py"]=r["new"]["program"].encode()
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w")as f:
        for path,blob in archive.items():
            f.writestr(zipfile.ZipInfo(path,date_time=(2026,12,16,0,0,0)),blob,compress_type=zipfile.ZIP_DEFLATED)
            if path.startswith("big5-00/")or path=="verify.py":atomic(DEST/"example"/path,blob)
    atomic(DEST/"repairs.zip",buf.getvalue())
    print(len(archive),len(buf.getvalue()))
if __name__=="__main__":main()
