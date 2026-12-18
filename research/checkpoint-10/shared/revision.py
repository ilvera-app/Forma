"""One exact finite-view update used by both settings. No domain test inside the updater."""
from joint import *
from sympy import Matrix
sys.path.insert(0,str(D.parents[1]/'checkpoint-01'))
from mechanics import batch,Edit,rejected
class View:
    def __init__(self,data):
        self.basis=Basis(data)
        self.M=Matrix(self.basis.M.astype(int).tolist())
        self.B=Matrix(self.basis.inv.round().astype(int).tolist())
        assert self.B*self.M==Matrix.eye(len(self.basis.support))
        self.held={k for k,t in enumerate(self.basis.terms) if len(t)<2}
        self.initial=self.held.copy()
        self.original=data
    def inspect(self,q):
        # q is a value on each known response pattern.
        coeff=self.B*Matrix(q.tolist())
        missing=[j for j,v in enumerate(coeff) if v and j not in self.held]
        if not missing:return coeff,None
        # The omitted coordinate's dual row constructs two histories with equal stored summaries.
        j=missing[0];delta=self.B[j,:]
        p=Matrix([[max(0,d) for d in delta]]);r=p-delta
        assert sum(p)==sum(r) and sum(p)>0
        assert p*self.M[:,sorted(self.held)]==r*self.M[:,sorted(self.held)]
        assert p*Matrix(q.tolist())!=r*Matrix(q.tolist())
        return coeff,dict(missing=missing,left=list(map(int,p)),right=list(map(int,r)))
    def answer(self,ids,q):
        coeff,gap=self.inspect(q)
        if gap:return None
        rows=[self.basis.known[tuple(self.original[i])] for i in ids]
        return sum(self.M[i,k]*coeff[k] for i in rows for k in self.held)/len(rows)
    def zoom(self,gap):self.held.update(gap['missing'])
def revision(tag,dev):
    gr,X=dev;view=View(X);S=view.basis.support
    u,v,w,z,i,j,*_=witness(S,5 if tag=='save' else 1)
    left,right=[np.array([np.flatnonzero((X==S[k]).all(1))[0] for k in pair]) for pair in [(u,v),(w,z)]]
    q=np.maximum(S[:,i],S[:,j])
    assert view.answer(left,q) is None
    coeff,gap=view.inspect(q)
    print(tag,'original dimensions',len(view.held)-1,'needed',[view.basis.terms[k] for k in gap['missing']])
    view.zoom(gap)
    agree=view.answer(left,q);opposite=view.answer(right,q)
    assert agree==Fraction(1,2) and opposite==1
    assert all(view.answer(left,col)==view.answer(right,col) for col in S.T)
    print('after revision',len(view.held)-1,'answers',agree,opposite)
    # A decision is derived from the retrieved evidence and an explicit hypothetical cost.
    def edit(s,k,v,source,*refs):
        return Edit(k,s[k].rev if k in s else 0,v,source,tuple((r,s[r].rev) for r in refs))
    s=batch({},[edit({},'episodes',tuple(left),'observed'),edit({},'price',Fraction(1,10),'observed'),edit({},'other','unrelated','observed')])
    s=batch(s,[edit(s,'forecast',agree,'derived','episodes')])
    def choose(s):
        return edit(s,'choice',s['forecast'].value-s['price'].value>Fraction(1,2),'derived','forecast','price')
    s=batch(s,[choose(s)])
    oldchoice=choose(s)
    dream=batch(s,[edit(s,'episodes',tuple(right),'imagined')],'imagined')
    assert all(not dream[k].valid for k in ['forecast','choice']) and s['choice'].valid
    dream=batch(dream,[edit(dream,'forecast',opposite,'derived','episodes')],'imagined')
    dream=batch(dream,[choose(dream)],'imagined')
    assert dream['choice'].value and dream['choice'].source=='imagined'
    assert rejected(s,[edit(s,'forecast',opposite,'imagined')])
    revised=batch(s,[edit(s,'episodes',tuple(right),'observed')])
    assert not revised['choice'].valid and not revised['forecast'].valid and revised['other'] is s['other']
    revised=batch(revised,[edit(revised,'forecast',view.answer(revised['episodes'].value,q),'derived','episodes')])
    assert rejected(revised,[oldchoice])
    revised=batch(revised,[choose(revised)])
    assert revised['choice'].value and not s['choice'].value
    price=batch(revised,[edit(revised,'price',Fraction(3,5),'observed')])
    assert not price['choice'].valid and price['forecast'] is revised['forecast']
    price=batch(price,[choose(price)])
    assert not price['choice'].value
    # Ask every proposed goal. Verify that views only grow when the answer is not determined.
    allq=questions(S,S.shape[1]).astype(int)
    acquired=0
    for target in allq.T:
        _,gap=view.inspect(target)
        if gap:
            acquired+=1;view.zoom(gap)
        assert view.answer(left,target)==Fraction(int(target[u])+int(target[v]),2)
    print('goal queries',allq.shape[1],'additional zooms',acquired,'end dimensions',len(view.held)-1)
    print('PASS imagined branch isolated, old evidence retained, stale rejected, preference change preserved prediction')
if __name__=='__main__':
    revision('save',sample_groups('development'))
    revision('code',code()[0])

