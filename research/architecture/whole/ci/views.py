"""Construct each query from its allowed experience prefix. No fitting or scoring here."""
from source import D,RAW,sha,Counter,defaultdict,json,sys,re,time
import numpy as np
from scipy import sparse
import math,hashlib
DATA=RAW/'corpus'
VIEWS=RAW/'views'
START=128
WIDTH=64
GAP=64
def load(path):return json.loads(path.read_bytes())
def put(path,data):
    if path.exists():assert load(path)==data,path
    else:path.write_text(json.dumps(data,indent=2))

def reserve(project):
    info=load(D/'census.json')[project]
    folder=DATA/project
    for name,h in info['data'].items():assert sha(folder/name)==h
    public=load(folder/'public.json')
    return public['jobs'],public['tests'],*(np.load(folder/(k+'.npy'),allow_pickle=False,mmap_mode='r')
                                          for k in ('offsets','rosters','observations'))

def coordinates(parts):
    labels={}
    ind=[]
    ptr=[0]
    for row in parts:
        ind.extend(sorted({labels.setdefault(x,len(labels)) for x in row}))
        ptr.append(len(ind))
    return sparse.csr_matrix((np.ones(len(ind),np.float32),np.array(ind,dtype=np.int32),
         np.asarray(ptr,dtype=np.int32)),shape=(len(ptr)-1,len(labels)),dtype=np.float32)

def terms(name):
    parts=re.findall(r'[A-Z]+(?![a-z])|[A-Z]?[a-z]+|[0-9]+',name)
    return {p.lower() for p in parts if len(p)>1}

def content(name,mode):
    normalize=lambda s:re.sub('[^0-9a-z]','',s.lower())
    if mode=='path':return {name}
    name=name.replace('\\','/')
    terminal=name.split('/')[-1].rsplit('.',1)[0] if '/' in name else name.split('.')[-1]
    if mode=='stem':
        s=normalize(terminal)
        return {s} if s else set()
    if mode=='core':
        s=normalize(terminal)
        t=re.sub('^(?:tests?|itcase)|(?:testcase|tests?|itcase|spec)$','',s)
        return {t} if t else set()
    if mode=='word':
        return terms(terminal)-{'test','tests','spec','java','case','main','src'}
    if mode=='context':
        return terms(name)-{'test','tests','spec','java','case','main','src','org','com'}
    raise ValueError(mode)

def link_matrices(jobs,tests):
    result={}
    size=len(jobs)
    universe=sorted(set(f for j in jobs for f in j['changes']))
    for mode in ('path','stem','core','word','context'):
        lex={f:content(f,mode) for f in universe}
        def items():
            for j in jobs:
                yield (term for f in j['changes'] for term in lex[f])
            if mode!='path':
                for t in tests:yield content(t,mode)
        all_rows=coordinates(items())
        result[mode]=(all_rows[:size],all_rows[size:])
    return result

def history_indices(jobs,begin,end):
    deny=set(h for i in range(begin,end) for h in jobs[i]['commits'])
    valid=np.array([i for i in range(begin-GAP) if deny.isdisjoint(jobs[i]['commits'])],dtype=np.int32)
    assert not len(valid) or valid[-1]<begin-GAP
    return valid

def row_totals(matrix):return np.asarray(matrix.sum(axis=1)).reshape(-1)
def ratio(a,b):return np.divide(a,np.maximum(1.e-9,b))
def clipdot(x,y):
    # Sparse overlaps between current and old changed paths, normalized by set lengths.
    common=(x@y.T).tocsr()
    r=row_totals(x)
    s=row_totals(y)
    rows=np.repeat(np.arange(len(r)),np.diff(common.indptr))
    denominator=r[rows]+s[common.indices]-common.data
    weighted=common.copy()
    weighted.data=ratio(common.data,denominator)
    return common,weighted

def block(begin,end,jobs,offset,roster,history,links,ntests):
    n=end-begin
    valid=history_indices(jobs,begin,end)
    if len(history)!=int(offset[begin-GAP]):raise ValueError('history must end exactly at the information cutoff')
    assert all(t<ntests for t in roster[offset[begin]:offset[end]])
    base=sparse.csr_matrix((np.ones(len(history),dtype=np.float32),roster[:len(history)],offset[:begin-GAP+1]),
                          shape=(begin-GAP,ntests))
    failed=sparse.csr_matrix((history.astype(np.float32),base.indices,base.indptr),shape=base.shape)
    m=base[valid]
    f=failed[valid]
    f.eliminate_zeros()
    rows=np.repeat(np.arange(n),np.diff(offset[begin:end+1]))
    cols=roster[offset[begin]:offset[end]]
    queries=np.arange(begin,end)
    features={}
    def add(key,v):
        v=np.asarray(v,dtype=np.float32)
        assert v.shape==cols.shape and np.isfinite(v).all(),key
        features[key]=v
    def past(k,v):add(k,v[cols])
    def current(k,v):add(k,v[rows])
    def gather(a):return np.asarray(a[rows,cols]).reshape(-1)
    def base_stats(tag,w):
        exposure=np.asarray(w@m).reshape(-1)
        nbad=np.asarray(w@f).reshape(-1)
        past(tag+'_n',exposure)
        past(tag+'_f',nbad)
        past(tag+'_rate',ratio(nbad,exposure))
        past(tag+'_shrunk',(nbad+.5)/(exposure+10))
        return nbad,exposure
    failure,observed=base_stats('all',np.ones(len(valid),np.float32))
    lag=begin-GAP-valid
    for width in (8,64,256):
        base_stats('recent'+str(width),(lag<=width).astype('f'))
    for width in (10,120):
        base_stats('decay'+str(width),np.exp2(-lag/width).astype('f'))
    def latest(which):
        out=np.zeros(ntests,np.int32)
        i,j=which.nonzero()
        np.maximum.at(out,j,valid[i]+1)
        return out
    last=latest(m)
    bad=latest(f)
    past('since_last',begin-GAP-last)
    past('since_bad',begin-GAP-bad)
    past('last_fail',((bad==last)&(last>0)).astype('f'))
    past('history_prop',observed/max(len(valid),1))
    # Uniformly weight at most one unit of negative evidence per prior job, even when many tests failed together.
    nbad_job=row_totals(f)
    bad_job=(nbad_job>0).astype('f')
    past('fractional',np.maximum(1,nbad_job).astype('f')**-1@f)
    past('solo',(nbad_job==1).astype('f')@f)
    past('base_rate',np.full(ntests,failure.sum()/max(observed.sum(),1.)))
    observed_names=np.diff(offset[queries[0]:queries[-1]+2])
    current('roster_count',observed_names)
    # Document frequencies use the available prefix only. Unseen keys get finite weight.
    for mode,(changes,targets) in links.items():
        h=changes[valid]
        x=changes[queries]
        frequency=np.asarray(h.sum(axis=0)).reshape(-1)
        c=row_totals(x)
        current(mode+'_volume',c)
        current(mode+'_unfamiliar',ratio(x@(frequency==0).astype('f'),c))
        current(mode+'_mean_freq',ratio(x@frequency,c))
        if mode!='path':
            overlap=gather(x@targets.T)
            add(mode+'_hits',overlap)
            add(mode+'_share',ratio(overlap,row_totals(targets)[cols]))
            add(mode+'_jac',ratio(overlap,c[rows]+row_totals(targets)[cols]-overlap))
            rare=np.log1p((len(valid)+1)/(1+frequency))
            add(mode+'_rare',gather(x.multiply(rare)@targets.T))
        if mode not in ('path','core','context'):continue
        common,matched=clipdot(x,h)
        for tag,k in [('raw',common),('sim',matched),('sharp',matched.power(3))]:
            if mode!='path' and tag=='raw':continue
            key=mode+'_'+tag
            weight=row_totals(k)
            current(key+'_support',weight)
            current(key+'_broken',ratio(k@bad_job,weight))
            current(key+'_peak',k.max(axis=1).toarray().ravel() if k.shape[1] else np.zeros(n))
            b=gather(k@f)
            a=gather(k@m)
            add(key+'_count',b)
            add(key+'_seen',a)
            add(key+'_rate',ratio(b,a))
            prior=(failure[cols]+.5)/(observed[cols]+10.)
            add(key+'_post',(b+prior)/(1+a))
            add(key+'_shift',(b-prior*a)/(1+a))
        if mode=='path':
            norm=1/np.maximum(1,frequency)
            add('conditional',gather((x.multiply(norm)@h.T)@f))
    values=np.stack(list(features.values()),axis=1)
    return values,list(features),valid

def build(project):
    start=time.perf_counter()
    jobs,tests,o,r,y=reserve(project)
    out=VIEWS/project
    out.mkdir(parents=True,exist_ok=True)
    links=link_matrices(jobs,tests)
    stats=[]
    names=[]
    for begin in range(START,len(jobs),WIDTH):
        end=min(begin+WIDTH,len(jobs))
        # Pass only the array prefix, copied to preclude backing-array access.
        prefix=y[:int(o[begin-GAP])].copy()
        x,fields,valid=block(begin,end,jobs,o,r,prefix,links,len(tests))
        if names:assert fields==names
        else:names=fields
        file=out/(str(begin)+'.npy')
        if file.exists():assert np.array_equal(np.load(file,allow_pickle=False),x)
        else:np.save(file,x,allow_pickle=False)
        stats.append(dict(start=begin,stop=end,rows=len(x),allowed=int(len(valid)),hidden_before=begin-GAP-len(valid),
                          digest=sha(file)))
    put(out/'view.json',dict(project=project,source=sha(DATA/project/'source.json'),fields=names,blocks=stats))
    print(project,len(jobs),len(tests),len(names),sum(v['rows'] for v in stats),round(time.perf_counter()-start,1),flush=True)

if __name__=='__main__':
    assert __debug__
    for split in sys.argv[1:]:
        assert split in ('fit','dev','A','B')
        for project in load(D/'bundles.json')[split]:build(project)
