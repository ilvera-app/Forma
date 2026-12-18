"""Confirm frozen artifact links and record the full local replay environment."""
from .focus_sources import LOCAL,OUT
from forma.paths import *
import platform,sys
from importlib.metadata import version

def verify():
    def pin(name):return read(OUT/(name+".json"))
    def link(record,field,path):
        require(pin(record)[field]==sha(path),f"Changed {path}")
    for name in ("action-model","risk-model"):
        link(name,"teacher",HOME/("studies/focus_teacher.py"if name=="action-model"else "studies/focus_risk.py"))
    for name,filename in [("action-model","actions"),("within","within"),("intent-model","intent")]:
        link(name,"model",LOCAL/(filename+".npz"))
    for model in ("rank","risk"):
        require(pin("risk-model")[model]["sha"]==sha(LOCAL/(model+".npz")),"Changed weights")
    for name,field,path in [
        ("data","policy","studies/FOCUS.md"),("within","contract","studies/FALSIFY.md"),
        ("coding-freeze","runtime","forma/focus.py"),("coding-freeze","runner","studies/focus_predict.py"),
        ("intent-model","script","studies/focus_words.py"),("intent-model","features","forma/focus_intent.py"),
        ("speed","engine","forma/focus_fast.py"),("pool","runtime","forma/focus_pool.py"),
        ("review-freeze","runtime","forma/focus_review.py"),("smoke","cli","forma/focus_trial.py")]:
        link(name,field,HOME/path)
    for name,field,filename in [("coding-freeze","submissions","code"),("intent-freeze","answers","readings"),
        ("review-freeze","answers","review"),("decisions","decisions","decisions"),("data","later","later"),
        ("challenge","future","verification"),("challenge","visible","challenge"),("data","visible","visible")]:
        link(name,field,LOCAL/(filename+".json"))
    require(pin("pool")["target"]==pin("order")["digest"]==key(read(LOCAL/"review.json")),"Replay")
    require(pin("order")["n"]==523 and pin("scores")["code"]["groups"]["all"]["n"]==133,"Coverage")
    require(pin("smoke")["decision_checks"]==3*523,"Screens")
    sources=[*HOME.glob("forma/focus*.py"),*HOME.glob("studies/focus*.py"),*HOME.glob("studies/falsify*.py"),
             HOME/"forma/apprentice.py",HOME/"forma/identify.py",HOME/"forma/lab.py",HOME/"studies/UNCERTAINTY.md"]
    for path in sources:
        if path.suffix==".py":compile(path.read_bytes(),str(path),"exec")
    files=[*sources,*LOCAL.rglob("*"),*OUT.glob("*.json")]
    return dict(python=sys.version,platform=platform.platform(),libraries={n:version(n)for n in
                ("numpy","scikit-learn","torch","threadpoolctl")},release=False,
                files={p.relative_to(HOME).as_posix():sha(p)for p in files if p.is_file()and p!=OUT/"manifest.json"})

if __name__=="__main__":
    data=verify()
    print(len(data["files"]),seal(OUT/"manifest.json",data))
