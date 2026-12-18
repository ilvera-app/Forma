"""Two concurrent readings. A fourth-layer state serves both signed heads."""
from continuation import *
from machine import (fc,norm,heads,gelu,softmax,half,unit,words,paired,expit,objection,reading,
                      vote,Assistant,SCOPE,CODE)
from bindings_live import RELATION,head,prior,parse
from concurrent.futures import ThreadPoolExecutor

def shared_local(local,sequence):
    enc=local.reader.encode(sequence,is_pretokenized=True)
    n=len(enc.ids)
    if not sequence or n>256:raise ValueError('unsupported request')
    w=local.w
    x=w['embeddings.word_embeddings.weight'][enc.ids]+w['embeddings.token_type_embeddings.weight'][0]
    x=norm(w,'embeddings.LayerNorm',x+w['embeddings.position_embeddings.weight'][:n],1.e-12)
    for i,layer in enumerate(local.layers):
        q,k,v=[heads(fc(layer,'attention.self.'+name,x),12) for name in ('query','key','value')]
        a=softmax(q@k.transpose(0,2,1)/np.float32(32**.5),axis=2)
        y=(a@v).transpose(1,0,2).reshape(n,384)
        z=norm(layer,'attention.output.LayerNorm',x+fc(layer,'attention.output.dense',y),1.e-12)
        x=norm(layer,'output.LayerNorm',z+fc(layer,'output.dense',gelu(fc(layer,'intermediate.dense',z))),1.e-12)
        if i==3:left=x
    mapping=np.array([i if i is not None else -1 for i in enc.word_ids])
    def pool(state):
        f=np.zeros((len(sequence)+1,384),dtype=np.float32)
        np.add.at(f,mapping+1,state)
        return half(unit(f[1:]))
    return pool(.5*(x+left)),pool(half(left))

class TwoViews:
    def __init__(self):
        self.lang=Assistant()
        self.models={k:profile(k)for k in MODES}
        self.pool=ThreadPoolExecutor(max_workers=1)
    def close(self):self.pool.shutdown()
    def condition(self,text):
        x=self.lang.local.encode(words(text))
        a=np.mean([paired(w,x)for w in self.lang.scope],0)
        doubt=expit(np.mean([objection(w,x)for w in self.lang.open]))
        return a,doubt
    def ask(self,text):
        state=self.pool.submit(self.condition,text)
        evidence=self.lang.semantic.run(text)
        second=np.mean([reading(w,*evidence)for w in self.lang.readers],0)
        first,doubt=state.result()
        direct=int(vote(first[None],second[None])[0])
        decision=direct if doubt<.5 else 0
        return dict(scope=SCOPE[decision],code=CODE[decision],candidate=direct,actor_time=first.tolist(),
           consequence=second.tolist(),open=float(doubt),permission=None)
    def small(self,sequence,hint):
        z,y=shared_local(self.lang.local,sequence)
        return prior(self.lang.effects,z,hint),y
    def graph(self,names,focus,turn):
        sequence,hint=parse(names,focus,turn)
        state=self.pool.submit(self.small,sequence,hint)
        x=self.lang.semantic.run(' '.join(sequence),RELATION,True)
        first,y=state.result()
        outputs={'prior':first}
        inputs=hint[:,:,[0,2,1,3,4,5,6,7,8]]
        for k,m in self.models.items():outputs[k]=head(m,k,x,y,inputs)
        choices=[set(v['edges'])for v in outputs.values()]
        possible=set.union(*choices)
        core=set.intersection(*choices)
        disputes=sorted(e for e in possible if '!'in e and e.replace('!','')in possible)
        return dict(views=outputs,common=sorted(core),possible=sorted(possible),disagreements=sorted(possible-core),
            proposed_vetoes=sorted(e for e in possible if '!'in e),conflicts=disputes,
            evidence='request wording only',open=True,permission=None)
def run(name):
    t0=time.perf_counter()
    pins=stamp_sources(MODES)
    earlier=load(ROOT/'continuation-first.json')
    assert earlier['context']==stamp(pins)
    schedule=dict(implementation=sha(Path(__file__)),protocol=sha(ROOT/'interleave.md'),sources=earlier['context'])
    if name!='sample':put(ROOT/'interleave-lock.json',schedule)
    info=load(HISTORY/'joined.json')
    with tempfile.TemporaryDirectory(prefix='forma-dual-')as tmp,contextlib.closing(TwoViews())as views:
        setup=elapsed(t0)
        path=Path(tmp)/'journal.sqlite'
        if name=='sample':
            duplicate(CACHE/'review4.sqlite',path)
            with contextlib.closing(Checkpoints(path))as db:
                at=db.head()
                times=defaultdict(list)
                while at!=earlier['parent']:
                    event=db.get(at,STREAM)
                    k=event['phase']
                    if k in ('ask','acts')and event['scope'][-1]%24==0:
                        t=time.perf_counter()
                        req=event['request']
                        reply=views.ask(req)if k=='ask'else views.graph(*req)
                        times[k].append(elapsed(t))
                        ensure(reply==event['details'],'changed numerical result')
                    at=db.parents[at]
                print('exact', {k:stats(v)for k,v in times.items()})
            return
        duplicate(BASE,path)
        with contextlib.closing(Record(path,earlier['context'],info))as record:
            original,entries=read_earlier(record.db,info)
            review(record,entries,False)
            observations(record)
            for k in ('ask','acts'):
                sample=load(CACHE/f'public-{k}.json')
                restarted=False
                for i,item in enumerate(sample):
                    start=time.perf_counter()
                    answer=views.ask(item)if k=='ask'else views.graph(*item)
                    record.commit(k,['archived',k,i],item,answer,start)
                    if not restarted and (i==215 or (k=='acts'and answer['disagreements'])):
                        restarted=True
                        record.restart()
                    if i%256==255:print(k,i+1,stats(record.timers[k]),flush=True)
            record.restart()
            record.validate(original)
            ensure(record.head==earlier['head'] and record.n==earlier['n']==1494,'different decision history')
            ensure(stamp_sources(MODES)==pins and schedule==load(ROOT/'interleave-lock.json'),'source changed')
            peak=psutil.Process().memory_info().peak_wset/2**20
            output=dict(head=record.head,parent=record.start,n=record.n,setup_ms=setup,context=record.context,
                original=len(original),controlled=earlier['controlled'],schedule=schedule,restarts=record.restarts,permission=None,
                timeline={k:stats(v)for k,v in record.timers.items()},peak_mib=peak,release=False)
            output['passes_cost']=peak<512 and all(v['ms'][1]<250 for v in output['timeline'].values())
            print(output,flush=True)
            file=ROOT/f'interleave-{name}.json'
            if not file.exists():put(file,output)
            else:ensure(output['head']==load(file)['head'],'inconsistent replay')
if __name__=='__main__':
    assert __debug__ and sys.argv[1]in ('first','repeat','sample')
    run(sys.argv[1])
