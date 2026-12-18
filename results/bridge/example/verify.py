"""Run with python verify.py from the extracted directory. Only the standard library is needed."""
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
