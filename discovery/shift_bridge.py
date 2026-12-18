"""Change the byte distribution without changing the learner or gate."""
from .recheck_bridge import *
from . import recheck_bridge as base

def draw(seed):
    return random.Random(seed).sample(range(256),4)

def prepare_shift():
    prev=read(FOLDER/"trial.json")
    f=base.FOLDER/"trial.json"
    files={**prev["files"],"shift_bridge":sha(__file__)}
    if not f.exists():
        seal(f,dict(seeds=[secrets.randbits(48)for _ in range(16)],files=files,runtime=prev["runtime"],
          encodings=KINDS,methods=base.ARMS2,design="uniform random four distinct history bytes; unchanged code"))
    p=read(f)
    require(p["files"]==files and p["runtime"]==sys.version and all(sha(HOME/"discovery"/(s+".py"))==v for s,v in files.items()),"changed code")
    return p

base.FOLDER=FOLDER/"shift"
base.BANK=BANK/"shift"
base.alphabet=draw
base.ARMS2=["adaptive","table"]
base.pin=prepare_shift
if __name__=="__main__":
    prepare_shift()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(5)as pool:list(pool.map(base.run,range(16)))
    base.grade_new()
