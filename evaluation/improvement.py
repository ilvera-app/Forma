from .freeze import *
from forma.mind import Mind
from forma.education import practice,BUCKETS


if __name__=="__main__":
    frozen()
    brain=Mind()
    rows=[]
    for i in range(BUCKETS):
        r=practice(brain,i)
        rows.append(r)
        print(i,r["verdict"]["decision"],r["evidence"]["average"],round(r["seconds"],2),flush=True)
    require(len({r["separation"]["partition"]for r in rows})==1,"Changed groups")
    stamp("improvement",rows,{"initial":brain.path})
