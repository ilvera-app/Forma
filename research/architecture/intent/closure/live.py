"""Warm single-request CPU profile. Includes neural inference and a real isolated checkpoint."""
from decision import *
import psutil,math,tempfile
sys.path.insert(0,str(I/'repair'))
compact_mode='--compact' in sys.argv
if compact_mode:
    from compact import Encoder,batch,LABEL,Pool,torch,words,Factor,arrays,Reader,materialize
else:
    from responsibility import Encoder,encode as batch,LABEL,Pool,torch,words
    from round2_bind import Factor,arrays
    from link_model import Reader
    from link_reader import materialize
from collections import Counter

R=I/'repair'
def samples():
    rows=[]
    for file,names in [('trial','Willow Copper Flint'),('transfer','Raven Lily Echo'),('mask','Pine Elm')]:
        for line in (I/'relations'/(file+'.txt')).read_text().splitlines():
            group,j,_,s=line.split('|')
            rows.append((names.split()[:3 if group=='three' else 2],int(j),s))
    for name,_,a,b,*_ in load(I/'check/situations.json'):
        rows.extend([([name],0,a),([name],0,b)])
    for file,names in [('challenge','Sable Kite Amber'),('clauses2','Fjord Dawn Plum'),('link_cases','Alder Iris Quartz')]:
        for line in (R/(file+'.txt')).read_text().splitlines():
            j,_,s=line.split('|')[-3:]
            rows.append((names.split(),int(j),s))
    return rows
def weights(name):return torch.load(R/name,weights_only=True,map_location='cpu')
def prepare():
    torch.set_num_threads(2)
    encoder=Encoder()
    pool=[]
    for state in weights('responsibility.pt'):
        model=Pool(768)
        model.load_state_dict(state)
        pool.append(model.eval())
    binder=Factor()
    binder.load_state_dict(weights('factor.pt'))
    link=Reader()
    link.load_state_dict(weights('link-reader.pt'))
    return encoder,pool,binder.eval(),link.eval(),weights('support2.pt')

@torch.inference_mode()
def query(bundle,turn):
    encoder,pool,binder,reader,bank=bundle
    names,focus,text=turn
    vec=encoder.embed([words(text)])
    if not names:
        x,mask=batch(vec)
        z=torch.stack([net(x,mask) for net in pool])[:,0]
        goal=int(z.mean(0).argmax())
        label=LABEL[goal] if int((z.argmax(1)==goal).sum())>=4 else 'clarify'
        return dict(interpretations=[label],questions=['scope'] if label=='clarify' else [],
                    details=dict(message=text,permission=None,decision='unverified'))
    tokens,features,owner,_,matches=arrays([(names,focus,text,None)],vec,bank)
    y=binder(tokens[owner],features).argmax(-1)
    logits,q=reader(tokens[owner],features)
    labels=logits.argmax(-1)
    addr=q.argmax(-1)
    events=[]
    fallback=set()
    for pos,k in enumerate(matches[0][1].tolist()):
        operation=bank[0][k]
        for j in range(len(names)):
            if y[j,pos]:fallback.add(str(j)+('!' if y[j,pos]==2 else '')+operation)
            code=int(labels[j,pos])
            if code:
                rec=dict(token=pos,entity=j,sign=1+(code-1)%2)
                if code<3:rec.update(kind='direct',action=operation)
                else:rec.update(kind='reference',address=int(addr[j,pos]))
                events.append(rec)
    result=materialize(events,sorted(fallback))
    return dict(interpretations=result['edges'],questions=result['unresolved'],
                details=dict(message=text,items=names,focus=focus,events=events,links=result['links'],
                    permission=None,decision='unverified'))

def main():
    before=digest((M/'connected.sqlite').read_bytes())
    bundle=prepare()
    prompts=[(None,None,s.split('|',1)[1]) for f in [I/'goals/questions.txt',R/'questions.txt',R/'archive2.txt']
             for s in f.read_text(encoding='utf8').splitlines()]
    language=samples()
    assert len(prompts)==240 and len(language)==312
    query(bundle,prompts[0])
    query(bundle,language[0])
    report={}
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/'live'
        copy_store(M/'connected.sqlite',db)
        j=Journal(db)
        for group,turns in [('receipts',prompts),('links',language)]:
            times=[]
            outputs=[]
            for sample in turns:
                start=time.perf_counter_ns()
                result=query(bundle,sample)
                j.add('proposal','reader',fingerprint(sample),**result)
                times.append((time.perf_counter_ns()-start)/1e6)
                outputs.append(result)
            j.restart()
            if compact_mode:
                original=load(D/(group+'-live.json'))
                report[group+'_differences']=[i for i,(a,b) in enumerate(zip(outputs,original,strict=True)) if a!=b]
            (D/(group+('-compact.json' if compact_mode else '-live.json'))).write_text(json.dumps(outputs))
            if group=='receipts':
                expected=load(R/'predictions2.json')['four_votes']
                changed=[i for i,(r,y) in enumerate(zip(outputs,expected,strict=True)) if r['interpretations']!=[y]]
            else:
                prior=load(R/'link_predictions.json')[:len(outputs)]
                changed=[i for i,(r,p) in enumerate(zip(outputs,prior,strict=True))
                    if r['details']['events']!=p['events'] or r['interpretations']!=materialize(p['events'],p['fallback'])['edges']]
            report[group]=dict(count=len(times),p95_ms=sorted(times)[math.ceil(.95*len(times))-1],changed=changed)
            print(group,report[group],flush=True)
        j.db.close()
    assert before==digest((M/'connected.sqlite').read_bytes())
    report['peak_mib']=psutil.Process().memory_info().peak_wset/2**20
    print(report['peak_mib'])
    (D/('compact.json' if compact_mode else 'live.json')).write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
