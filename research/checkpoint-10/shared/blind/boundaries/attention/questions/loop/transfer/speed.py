from fast import *
from statistics import median
def main():
    m=archive()
    items=batch()+read(HERE/'validation.json')+read(HERE/'test.json')
    models=[];panels={}
    for cls in [World,Fast]:
        start=time.perf_counter()
        worlds={d:cls(d,mem) for d,mem in m.items()}
        print('build',cls.__name__,time.perf_counter()-start)
        models.append(worlds)
    for d,w in worlds.items():
        Q=grids(d)[2]
        panels[d]=Q,table(w.rules,Q)
    def trial(ws):
        start=time.perf_counter();records=[]
        for _,_,_,d,e in items:
            w=ws[d];ep=run(w,e)
            p=project(w,ep,*panels[d])[1]
            records.append((ep,p.tobytes()))
        return time.perf_counter()-start,records
    _,reference=trial(models[0])
    timing=[[],[]]
    for j in range(5):
        for i in ([0,1] if j%2==0 else [1,0]):
            t,r=trial(models[i])
            assert reference==r
            timing[i].append(t)
    print('identical',len(reference),'times',timing)
    print('median seconds',list(map(median,timing)),'ratio',median(timing[0])/median(timing[1]))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
