from collect import D,np
from collections import Counter
from freeze import hist

def pack(row,words,budget):
    pairs=Counter(map(int,row)).most_common()
    bits='1'
    for s,c in pairs:
        bits+=words[s] if s in words else words[-1]+format(s,'016b')
        bits+=format(c-1,'06b')
    if len(bits)>budget*8:
        bits='0'+''.join(format(s,'016b')+format(c-1,'06b') for s,c in pairs[:(8*budget-1)//22])
    return int(bits.ljust(8*budget,'0'),2).to_bytes(budget,'big')

def unpack(blob,reverse):
    bits=format(int.from_bytes(blob,'big'),'0'+str(8*len(blob))+'b')
    pos=1;left=64;result={}
    while left and pos<len(bits):
        s=-1
        if bits[0]=='1':
            start=pos
            while bits[start:pos] not in reverse:pos+=1
            s=reverse[bits[start:pos]]
        elif pos+22>len(bits):break
        if s==-1:
            s=int(bits[pos:pos+16],2);pos+=16
        c=int(bits[pos:pos+6],2)+1;pos+=6
        result[s]=c;left-=c
    assert left>=0
    return result,left

def views(rows,alphabet,model,budget):
    X=hist(rows,alphabet)
    ix=np.searchsorted(alphabet,model['symbols'])
    prior=np.zeros(len(alphabet));prior[ix]=model['prior']
    yield 'exact',X
    yield 'sample',hist(rows[:,:budget//2],alphabet)*128/budget
    def fill(a):
        return a+(1-a.sum(1,keepdims=True))*prior
    top=np.argsort(-prior)[:budget]
    a=np.zeros_like(X);a[:,top]=X[:,top]
    tail=prior.copy();tail[top]=0
    if tail.sum():a+=(1-a.sum(1,keepdims=True))*tail/tail.sum()
    yield 'frequent',a
    a=np.zeros_like(X)
    j=np.argsort(-X,axis=1)[:,:budget*8//22]
    np.put_along_axis(a,j,np.take_along_axis(X,j,1),axis=1)
    yield 'sparse',fill(a)
    # 3 possible states per edit. A fixed base-three identifier takes 13 bits.
    # Since a history has 64 calls, each positive count costs six bits.
    j=np.argsort(-X,axis=1)[:,:budget*8//19]
    a=np.zeros_like(X)
    np.put_along_axis(a,j,np.take_along_axis(X,j,1),axis=1)
    yield 'ternary',fill(a)
    for k in model.files:
        if not k.startswith('axes'):continue
        mu=model['mean'+k[4:]]
        axes=model[k][:budget//2]
        coeff=((X[:,ix]-mu)@axes.T).astype(np.float16)
        a=np.zeros_like(X);a[:,ix]=np.maximum(0,mu+coeff.astype(float)@axes)
        yield k,a/a.sum(1,keepdims=True)
    words=dict(zip([*map(int,model['symbols']),-1],model['words'].tolist()))
    reverse={v:k for k,v in words.items()}
    a=np.zeros_like(X)
    for i,row in enumerate(rows):
        blob=pack(row,words,budget)
        result,left=unpack(blob,reverse)
        assert len(blob)==budget
        for s,c in result.items():
            idx=np.searchsorted(alphabet,s)
            a[i,idx]=c/64
            assert X[i,idx]==c/64
        assert left==64-sum(result.values())
    yield 'prefix',fill(a)
