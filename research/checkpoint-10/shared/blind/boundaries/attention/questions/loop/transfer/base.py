import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from forecast import *
def archive():
    return memories()['learned']
def batch():
    return read(ROOT/'test.json')
def run(w,e):
    return feedback(w,e,'loop')
if __name__=='__main__':
    import cProfile,pstats
    with threadpool_limits(limits=1):
        m=archive();ws={d:World(d,r) for d,r in m.items()};tasks=batch()
        pr=cProfile.Profile()
        pr.enable()
        for pkg,path,line,d,e in tasks:run(ws[d],e)
        pr.disable()
        pstats.Stats(pr).strip_dirs().sort_stats('tottime').print_stats(18)
