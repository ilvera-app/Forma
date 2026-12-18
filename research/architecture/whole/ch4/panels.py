"""Strip labels in a separate process. The old cases have already been exposed."""
from supply import *
I=ROOT.parents[1]/'intent'
sys.path.insert(0,str(I/'linked'))
from recount import label_names,groups,accepted
SCOPE=('clarify','shared','personal','timed')
CODE=(0,15,3,1)
WINDOWS=[[0],[1],[2],[3],[4],[5],[0,6],[7],[1,2],[0,1],[0,2],[0,7],[1,7],[2,7],[0,1,2,7]]
def panels():
    rows=[(y,t) for lines in groups().values()for y,t in lines]
    addition=[line.split('|') for line in (I/'assurance/questions.txt').read_text(encoding='utf8').splitlines()]
    rows+=[(y,t) for y,t,_ in addition]+[('clarify',t) for _,_,t in addition]
    actions=label_names()
    assert len(rows)==768 and len(actions)==552
    return dict(ask=[t for _,t in rows],acts=[[n,f,t] for n,f,t,y in actions]),dict(ask=[y for y,_ in rows],acts=[sorted(y)for n,f,t,y in actions])
def emit():
    visible,_=panels()
    for k,data in visible.items():
        dest=CACHE/('public-'+k+'.json')
        put(dest,data)
        put(ROOT/('index-'+k+'.json'),dict(rows=len(data),digest=sha(dest),exposed=True))
if __name__=='__main__':
    assert __debug__
    emit()
