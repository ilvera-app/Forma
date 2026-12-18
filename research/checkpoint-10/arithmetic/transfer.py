from base import *
from oracle import outcomes
from search import vocab,generator,blind
import subprocess
modes=('base','blind','learned','hand')
budget=16384
def freeze():
    return {f:sha((D/f).read_bytes()) for f in ('boundary.md','protocol.md','base.py','discover.py','prior.py','proof.py','search.py','transfer.py','score.py','extract.py','oracle.py','source.mjs','lessons.json','prior.json','library.json','verified.json')}
def compiled(e,ops):
    if isinstance(e,int):return lambda x:e
    if isinstance(e,str):
        i=int(e[1:]);return lambda x:x[i]
    a=compiled(e[1],ops);b=compiled(e[2],ops);fn=ops[e[0]]
    return lambda x:fn(a(x),b(x))
def predict(e,ops,grid):
    try:return tuple(map(compiled(e,ops),grid))
    except ZeroDivisionError:return None
def build(bank,ops,grids):
    result=[{} for _ in grids]
    for j,e in enumerate(bank):
        call=compiled(e,ops)
        for h,x in zip(result,grids):
            try:y=tuple(map(call,x))
            except ZeroDivisionError:continue
            if len(set(y))>=2:h.setdefault(y,(j+1,e))
    return result
def tasks():return list(map(json.loads,(D/'tasks.jsonl').read_text().splitlines()))
def banks(d):
    core=generator(d,'base',budget)
    extra=[e for e in generator(d,'learned',budget) if 'new' in str(e)][:4096]
    assert len(extra)==4096
    return core,core[:12288]+extra
def main():
    tick=time.perf_counter()
    if (D/'freeze.json').exists():raise RuntimeError('use a fresh directory to regenerate')
    save('freeze.json',freeze())
    subprocess.run([sys.executable,'-B','extract.py'],cwd=D,check=True)
    records=tasks();print('seconds after collection',round(time.perf_counter()-tick,2),flush=True)
    with (D/'predictions.jsonl').open('w') as f:
        for d in range(1,5):
            _,x,y,_=grids(d)
            raw=[x.tolist(),y.tolist()]
            start=time.perf_counter();core,extended=banks(d)
            print('arity',d,'bank seconds',round(time.perf_counter()-start,3),flush=True)
            selected=[(j,[tuple(outcomes(r[5],a)) for a in (x,y)]) for j,r in enumerate(records) if r[4]==d]
            for mode in modes:
                start=time.perf_counter();bank=core if mode=='base' else extended
                index=build(bank,vocab(mode),raw)
                for j,targets in selected:
                    picks=[h.get(target,(None,None)) for h,target in zip(index,targets)]
                    f.write(json.dumps([j,mode,picks])+'\n')
                print(mode,len(index[0]),len(index[1]),'seconds',round(time.perf_counter()-start,3),flush=True)
    assert load('freeze.json')==freeze()
    save('seal.json',{f:sha((D/f).read_bytes()) for f in ['tasks.jsonl','predictions.jsonl']})
    print('sealed',round(time.perf_counter()-tick,2))
if __name__=='__main__':main()
