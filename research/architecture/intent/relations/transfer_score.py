from transfer import *

def fresh():
    prompts=[];answers=[];kind=[]
    for line in (D/'transfer.txt').read_text().splitlines():
        group,focus,keys,turn=line.split('|')
        names=['Raven','Lily']+(['Echo'] if group=='three' else [])
        prompts.append((names,int(focus),turn,None))
        answers.append(set(keys.split()))
        kind.append(group)
    assert Counter(kind)==dict(known=12,new=16,three=6,none=6)
    return prompts,answers,kind

def assess(enc,group,extra):
    prompts,answers,kind=group
    vecs=enc.embed([words(p[2]) for p in prompts])
    bank=bank_for(enc,extra)
    out={'guided':propose(prompts,vecs,bank),'blind':propose(prompts,vecs,bank,blind=True),
         'disabled':propose(prompts,vecs,bank,remove=True),'original':read(prompts,vecs,bank,1),
         'random':read(prompts,vecs,bank,0)}
    if extra==2:
        swap=dict(print='summarize',summarize='print')
        changed=propose(prompts,vecs,([swap.get(s,s) for s in bank[0]],bank[1]))
        assert changed==[[[i,swap.get(t,t),*r] for i,t,*r in ex] for ex in out['guided']]
    scores={name:grades(p,answers,kind) for name,p in out.items()}
    for k,data in scores.items():
        print(extra,k,{g:v['exact'] for g,v in data.items()},'reversals',sum(v.get('reversed',0) for v in data.values()),flush=True)
    links=[(i,j,bank[0].index(task),pol,loc) for i,ex in enumerate(out['guided']) for j,task,pol,loc,*_ in ex]
    features=torch.stack([vecs[i][loc,1] for i,j,c,p,loc in links]).numpy()
    return scores,out,[np.array(links,dtype='<i4').tobytes(),features.tobytes()],bank[0]

def main():
    for path in ('frozen.txt','follow.txt'):
        for line in (D/path).read_text(encoding='utf-8-sig').splitlines():
            name,sha=line.split()
            assert digest((D/name).read_bytes())==sha.lower()
    enc=Encoder()
    a,turns,blobs,bank=assess(enc,fresh(),2)
    b,old,_,_=assess(enc,examples(),1)
    g=a['guided']
    passed=(g['new']['exact']>=max(10,a['original']['new']['exact']+5)
            and not any(v.get('reversed') for v in g.values()))
    report=dict(fresh=a,regression=b,passed=passed)
    (D/'transfer-results.json').write_text(json.dumps(report,indent=2))
    (D/'transfer-edges.json').write_bytes(encode(dict(fresh=turns,regression=old)))
    with tempfile.TemporaryDirectory() as t:
        path=Path(t)/'db'
        copy_store(D/'relations.sqlite',path)
        m=Checkpoints(path)
        # Unique action IDs use the first position of each card in the bank.
        note=dict(bank=bank,model=digest((D/'guided.pt').read_bytes()),refs=[digest(b) for b in blobs],
                  active=False,permission=None,origin='authored few-shot test')
        h=m.commit(m.head(),'action guidance test',{'intent/guidance':note,'intent/guidance-input':fresh()[0]},blobs=blobs)
        m.close()
        m=Checkpoints(path)
        assert m.head()==h and m.get(h,'intent/guidance')==note
        assert all(m.bytes(digest(b))==b for b in blobs)
        assert not m.get(h,'intent/release')['enabled']
        m.close()
        copy_store(path,D/'guided.sqlite')
    print('passed',passed)
if __name__=='__main__':main()
