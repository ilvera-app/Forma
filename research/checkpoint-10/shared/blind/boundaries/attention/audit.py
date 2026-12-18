from second import *
import second
def trace(ex,model):
    n,M,t,y=ex
    a=np.zeros_like(n);b=a.copy();log=[]
    while True:
        answer,ids,F=enhanced(n,M,t,a,b)
        if ids is None:break
        j=ids[choose('protect' if model is None else 'both',F,model,None).argmax()]
        log.append((int(j),int(n[j]),int(y[j])))
        a[j]=y[j];b[j]=n[j]-y[j]
    assert np.array_equal(answer,outcome(ex))
    return log
def main():
    run.policy=choose
    models={k:pickle.loads((A/(k+'.pkl')).read_bytes()) for k in ('fraction','both')}
    for tag in ('fresh','archive','new'):
        if tag=='archive':
            rows=np.load(D/'eval.npz')['rows'];pairs=list(zip(rows,np.roll(rows,1,axis=0)))
        else:
            rows=np.load(A/(tag+'.npy'));pairs=list(zip(rows[::2],rows[1::2]))
        ex=[example(a,b,16) for a,b in pairs]
        res={}
        for name in ['density','protect',*models]:
            run.visible=enhanced if name in ('protect','both') else old
            res[name]=play(ex,name,models.get(name))
        print(tag,{k:int(v.sum()) for k,v in res.items()})
        if tag=='new':
            diff=res['both']-res['protect']
            print('wins ties losses',sum(diff<0),sum(diff==0),sum(diff>0))
            for i in [diff.argmin(),diff.argmax()]:
                print('case',i,'oracle',teacher(ex[i])[0],'pattern index, label cost, source A count')
                for k in ('protect','both'):
                    log=trace(ex[i],models.get(k))
                    assert sum(x[1] for x in log)==res[k][i]
                    print(k,res[k][i],log)
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
