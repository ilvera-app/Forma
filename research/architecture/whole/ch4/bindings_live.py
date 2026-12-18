"""Live signed reading. Preserve alternatives and source provenance, including explicit disagreement."""
from machine import *
RELATION='The speaker wants the action to be performed.'
def parse(names,focus,text):
    if not isinstance(text,str)or not text.strip():raise ValueError('missing request')
    if not isinstance(names,(list,tuple)) or not (1<=len(names)<=3 and 0<=focus<len(names)):
        raise ValueError('unsupported manifest')
    labels=[s.casefold()for s in names]
    if len(set(labels))!=len(names)or any(words(n)!=[n]for n in labels):raise ValueError('unknown participant')
    tokens=words(text)
    mark=[labels.index(w) if w in labels else -1 for w in tokens]
    sequence=[];seen={}
    for w,j in zip(tokens,mark):
        if j==-1:sequence.append(w)
        else:
            if j not in seen:seen[j]=('alpha','beta','gamma')[len(seen)]
            sequence.append(seen[j])
    n=len(mark)
    if n==0 or n>240:raise ValueError('unsupported length')
    features=np.zeros((len(names),n,9),np.float32)
    positions=np.arange(n)
    for j in range(len(names)):
        f=features[j]
        f[:,0]=int(j==focus)
        f[:,1]=1.
        f[:,2]=float(j in mark)
        for i,k in enumerate(mark):
            if k<0:continue
            base=3 if j==k else 6
            f[i,base]=1
            r=positions-i
            for ix,t in [(1,1),(2,-1)]:
                f[:,base+ix]=np.maximum(f[:,base+ix],np.exp(-abs(r)/4)*(r*t>0))
    return sequence,features

def describe(op,role):
    proposals=set()
    witnesses=[]
    for i,k in enumerate(op.argmax(1)):
        if not k:continue
        targets=role[:,i].argmax(1).tolist()
        task=OPS[k-1]
        witnesses.append(dict(operation=task,source=i,targets=targets))
        for j,sign in enumerate(targets):
            if sign:proposals.add(str(j)+('!' if sign==2 else '')+task)
    return dict(edges=sorted(proposals),anchors=witnesses)
def prior(w,x,hint):
    x=gelu(fc(w,'stem.1',x*19.6))
    op=fc(w,'action',x)
    joined=np.concatenate([np.broadcast_to(x,(len(hint),*x.shape)),fc(w,'roles',hint)],2)
    h=fc(w,'reduce',joined)
    for j in range(3):h=h+gelu(conv(w,'context.'+str(j),h))
    return describe(op,fc(w,'polarity',h))
def one(w,x,y,hint,mode):
    a=gelu(fc(w,'linguistic.1',x*19.6))
    b=gelu(fc(w,'lexical.1',y*19.6))
    if mode=='local':a*=0
    if mode=='semantic':b*=0
    offset=np.arange(len(x))
    rel=np.clip(offset[None,:]-offset[:,None],-12,12)+12
    z=fc(w,'arrow',a)
    q=expit(z[:,0])
    support=(expit(z[:,1:25]@z[:,25:].T/np.float32(math.sqrt(24))+w['position.weight'][rel,0])*q[:,None]).T
    u=support.max(1)
    v=1-(1-support).prod(1)
    extra=np.stack([q,u,v,q*v],1)
    if mode=='local':extra*=0
    body=gelu(fc(w,'turn.1',np.concatenate((a,b),1)))
    base=np.concatenate([body,extra],1)
    op=softmax(fc(w,'occurrence.1',base),axis=1)
    joined=np.concatenate((np.broadcast_to(base,(len(hint),*base.shape)),fc(w,'reference',hint)),2)
    h=fc(w,'merge',joined)
    for j in range(3):h=h+gelu(conv(w,'bind.'+str(j),h))
    roles=softmax(fc(w,'polarity',h),axis=2)
    return op,roles
def profile(mode):
    bundle=[]
    for seed in (119,457):
        path=CACHE/f'signed-{mode}-{seed}.safetensors'
        if sha(path)!=load(ROOT/(path.stem+'.json'))['weights']:raise ValueError('different snapshot')
        bundle.append(weights(path))
    return bundle
def head(nets,mode,x,y,hint):
    results=[one(p,x,y,hint,mode) for p in nets]
    a,b=[np.mean(z,0) for z in zip(*results)]
    return describe(a,b)
def graph(net,models,names,focus,turn):
    sequence,hint=parse(names,focus,turn)
    z=net.local.encode(sequence)
    outputs={'prior':prior(net.effects,z,hint)}
    if models:
        x=net.semantic.run(' '.join(sequence),RELATION,True)
        states,mapping=net.local.encode(sequence,4)
        y=np.zeros((len(sequence)+1,384),dtype=np.float32)
        np.add.at(y,mapping+1,states)
        y=half(unit(y[1:]))
        # The older encoder has [focus, valid, mentioned]. The new heads use
        # [focus, mentioned, valid] as in adapt.features. Keep both ABIs explicit.
        inputs=hint[:,:,[0,2,1,3,4,5,6,7,8]]
        for k,m in models.items():outputs[k]=head(m,k,x,y,inputs)
    choices=[set(v['edges'])for v in outputs.values()]
    possible=set.union(*choices)
    core=set.intersection(*choices)
    disputes=sorted(e for e in possible if '!' in e and e.replace('!','') in possible)
    # Agreement on a reading is not the independent acceptance of an obligation.
    return dict(views=outputs,common=sorted(core),possible=sorted(possible),disagreements=sorted(possible-core),
            proposed_vetoes=sorted(e for e in possible if '!' in e),conflicts=disputes,
            evidence='request wording only',open=True,permission=None)
def smoke():
    model=Assistant()
    inputs=load(CACHE/'public-acts.json')
    old=load(I/'linked/integration.json')
    errors={r['index']+{'archive':0,'dispatch':432,'branches':492}[r['source']]:r for r in old['errors']}
    bad=[]
    for i,(names,foc,turn)in enumerate(inputs):
        v=graph(model,{},names,foc,turn)
        if i in errors and v['common']!=errors[i]['candidate']['proposal']:bad.append(i)
    print('historical errors preserved',len(errors),'differences',bad,flush=True)
    assert not bad
if __name__=='__main__':
    assert __debug__
    smoke()
