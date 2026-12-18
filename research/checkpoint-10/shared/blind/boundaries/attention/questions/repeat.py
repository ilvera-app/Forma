from score import *
import design,score
import inspect
def main():
    cases=json.loads((P/'all.json').read_text())
    original=design.pool
    tree=design.tree
    # Change only the pool seed and the opening question for the matched control.
    src=inspect.getsource(original).replace('411+d','poolseed+d')
    match=inspect.getsource(tree).replace('def tree(h,Y,method):','def matched(h,Y,method,first):').replace('nodes.append(int(ids[j]))','if depth==0:j=int(np.flatnonzero(ids==first)[0])\n            nodes.append(int(ids[j]))')
    ns=dict(vars(design));exec(src+'\n'+match,ns)
    combined=[]
    for seed in range(841,846):
        ns['poolseed']=seed
        design.pool=score.pool=ns['pool']
        trees={}
        for d in range(2,6):
            _,_,H,Y=tasks(d)
            synth=tree(H,Y,'synth')
            trees[str(d)]={'random':tree(H,Y,'random'),'small':ns['matched'](H,Y,'disagree',synth[0]),'disagree':tree(H,Y,'disagree'),'ordinary':tree(H,Y,'ordinary'),'synth':synth}
        R,_=run(trees,cases)
        pkg=np.array([v[0] for v in cases])
        z=np.stack([R[pkg==p,:,1].mean(0) for p in np.unique(pkg)])
        combined.append(z)
        print(seed,'random matched-opening disagreement ordinary synth',z.mean(0)[:,0].round(5),flush=True)
    total=np.mean(combined,0)
    print('average',total.mean(0))
    ix=np.random.default_rng(411).integers(len(total),size=(10000,len(total)))
    for i,name in enumerate(['random','same-first','disagree','ordinary']):
        diff=total[:,-1]-total[:,i]
        print('synth minus',name,diff.mean(0),np.quantile(diff[ix].mean(1),[.025,.975],axis=0))
    np.save(P/'replications.npy',np.array(combined))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
