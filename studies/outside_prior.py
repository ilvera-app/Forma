"""Reference anonymous single-goal search and runtime cost. No target access."""
from forma.paths import *
from forma.quality import default_models,plan
from forma.imagine import Situation
from forma.joint import Joint
from forma.transfer import Library
from forma.python_edge import definition
from .outside import TEST,OUT
import time,sys
CAP=420

def predict(worker):
    fixed=read(OUT/"data.json")
    require(sha(TEST/"visible.json")==fixed["observations"],"Different questions")
    mind=Joint()
    models=default_models()[0],mind.branch("survive")
    library=Library(name="whole-concepts")
    for j,(k,rows) in enumerate(read(TEST/"visible.json").items()):
        if j%3!=worker:continue
        record=[]
        for r in (rows,rows[::-1]):
            s=Situation(r);clock=time.perf_counter()
            remembered,_=library.suggest(mind,s)
            answers,_=plan(mind,s,"",None,recalled=remembered,budget=CAP,models=models)
            opts=[]
            for point in answers.matches:
                if not point.t.uses:continue
                try:code=definition("compute",tuple(f"x{i}"for i in range(s.input_n)),point.t)
                except ValueError:continue
                opts.append(code)
            require(answers.evaluated<=CAP,"Cost")
            record.append(dict(program=opts[0]if opts else None,used=answers.evaluated,ms=(time.perf_counter()-clock)*1000))
        seal(TEST/"prior"/(k+".json"),dict(version=sha(__file__),predictions=record,visible=key(rows)))
    print("finished",worker)
if __name__=="__main__":predict(int(sys.argv[1]))
