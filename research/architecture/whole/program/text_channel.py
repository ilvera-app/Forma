"""Optional frozen language sensor. Hashes refer to the prior local MiniLM installation."""
from records import Data,unlabelled,D,RAW,path_for,sha,load,put,time,sys,np
from ground import tokens
import os,json
BASE=D.parents[1]/'intent'
DIRECTORY=BASE/'relations/encoder'
def sensor():
    return {f:sha(BASE/f)for f in ('closure/compact.py','closure/kernel.py','assurance/features.py',
                                     'relations/encoder/hashes.txt','relations/encoder/model.safetensors',
                                     'relations/encoder/tokenizer.json')}

def channel(split):return RAW/(split+'-sensor')
def pins(split):
    return dict(feature=sha(D/'text_channel.py'),sensor=sensor(),base=sha(path_for(split)/'manifest.json'),
                source=load(D/'partition.json')[split]['hashes'][split+'-public.json'])
def emit(split):
    assert __debug__
    src=pins(split)
    root=channel(split)
    if (root/'built.json').exists():
        assert load(root/'built.json')['pins']==src
        return
    root.mkdir(exist_ok=True)
    sys.path.insert(0,str(BASE/'assurance'))
    import features,torch
    torch.set_num_threads(1)
    os.environ['TOKENIZERS_PARALLELISM']='false'
    t=time.perf_counter()
    d=Data(split)
    public,tables=unlabelled(split)
    enc=features.Encoder()
    saved={}
    shape={}
    starts={}
    durations={}
    verify={}
    for slot in ('header','question'):
        t0=time.perf_counter()
        if slot=='header':
            labels=[s for r in public for s in tables[r['table']]['header']]
            assert len(labels)==d.splits['c'][-1]
            mapping={x:j for j,x in enumerate(dict.fromkeys(labels))}
            indexes=np.asarray([mapping[v]for v in labels],dtype='i')
            np.save(root/'map.npy',indexes,allow_pickle=False)
            saved['map.npy']=sha(root/'map.npy')
            items=list(mapping)
        else:items=[s['request']for s in public]
        tmp=root/(slot+'.partial')
        written=0;worst=0.;longest=0
        with tmp.open('wb') as out:
            for a in range(0,len(items),1024):
                ws=[[s for s,_,_ in tokens(v)]for v in items[a:a+1024]]
                longest=max(longest,max(map(len,ws)))
                vectors=features.minibatch(enc,ws)
                if slot=='question':assert all(len(x)==w for x,w in zip(vectors,d.widths['q'][a:],strict=False))
                if (a//1024)%4==0:
                    i=0
                    sample=enc.embed([ws[i]])[0]
                    worst=max(worst,float((sample-vectors[i]).abs().max()))
                    assert worst<.001
                x=torch.cat([v[:,1].mean(0,keepdim=True) if slot=='header'else v[:,1]for v in vectors])
                assert torch.isfinite(x).all()
                out.write(x.numpy().astype('<f2').tobytes())
                written+=len(x)
                if (a//1024)%10==0:print(split,slot,a,len(items),round(time.perf_counter()-t0,1),flush=True)
        if slot=='header':assert written==len(items)
        else:assert written==d.splits['q'][-1]
        shape[slot]=[written,384]
        final=root/(slot+'.bin')
        if final.exists():
            assert sha(final)==sha(tmp)
            tmp.unlink()
        else:tmp.replace(final)
        saved[final.name]=sha(final)
        durations[slot]=time.perf_counter()-t0
        verify[slot]=dict(worst_sample=worst,longest=longest)
    put(root/'built.json',dict(pins=src,files=saved,shapes=shape,report=verify))
    import psutil
    put(D/('sensor-'+split+'.json'),dict(manifest=sha(root/'built.json'),seconds=time.perf_counter()-t,
              timing=durations,estimated_peak_mib=psutil.Process().memory_info().peak_wset/2**20,checks=verify))
    print(split,'finished',durations,flush=True)

class Sensor:
    def __init__(self,d):
        self.d=d;path=channel(d.split)
        meta=load(path/'built.json')
        assert pins(d.split)==meta['pins']
        for k,v in meta['files'].items():assert v==sha(path/k)
        self.index=np.load(path/'map.npy',allow_pickle=False)
        self.raw={k:np.memmap(path/(k+'.bin'),dtype='<f2',mode='r',shape=tuple(w)) for k,w in meta['shapes'].items()}
    def view(self,ids,b):
        for slot,k in [('header','c'),('question','q')]:
            mask=b[k+'mask']
            i=np.where(mask,self.d.splits[k][ids,None]+np.arange(mask.shape[1]),0)
            if slot=='header':i=self.index[i]
            v=self.raw[slot][i].astype('f')
            v[~mask]=0.
            b[k+'context']=v
        return b

if __name__=='__main__':
    for s in sys.argv[1:]:
        assert s in ('train','dev','test')
        emit(s)
