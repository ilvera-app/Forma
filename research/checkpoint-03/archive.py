"""Use the existing project interpreter on parsed data. No package modules imported."""
from pathlib import Path
import pickletools,gzip,os,json,subprocess,shutil,collections,time
D=Path(__file__).resolve().parent
G=D.parents[1]/'fork_az/guided'
P=G/'proj2'
def inputs():
    fields=[]
    with (G/'pred1/data.pkl').open('rb') as f:
        f.seek(152100489)
        for op,arg,pos in pickletools.genops(f):
            if op.name=='APPENDS':break
            if op.name=='SHORT_BINUNICODE':fields.append(arg)
            else:assert op.name in ('EMPTY_LIST','MEMOIZE','FRAME','MARK')
    assert fields[0]=='inputs' and len(set(fields[1:]))==480
    return fields[1:]
def run(units,mode,values=None):
    out={};fail=0
    worker=D/'worker.cjs'
    for k in range(0,len(units),100):
        batch=units[k:k+100]
        job=[]
        for r in batch:
            path=Path(r['file']).resolve()
            assert path.is_relative_to((G/'g2/units').resolve()) and path.suffix=='.js'
            job.append(dict(id=r['id'],src=path.read_text(encoding='utf8'),inputs=r.get('inputs')))
        cmd=[shutil.which('node'),'--permission','--allow-fs-read='+str(P),'--allow-fs-read='+str(worker),'--max-old-space-size=400','--disable-warning=SecurityWarning',str(worker)]
        proc=subprocess.run(cmd,cwd=D,input=json.dumps(dict(mode=mode,units=job,inputs=values)).encode(),capture_output=True,timeout=60,env={'SystemRoot':os.environ.get('SystemRoot','C:/Windows'),'NODE_ENV':'test'})
        if proc.returncode:raise RuntimeError(proc.stderr[:500])
        ans=json.loads(proc.stdout);fail+=ans['fail']
        out.update({int(i):v for i,v in ans['results'].items()})
    print('IR',mode,'units',len(units),'returned',len(out),'guard failures',fail,flush=True)
    return out
def prepare():
    xx=inputs()
    strings=[];nums=[];n=0
    for p in sorted((P/'out').glob('*/read.json.gz')):
        with gzip.open(p,'rt',encoding='utf8') as f:data=json.load(f)
        for r in data['rows']:
            v=r.get('real') or []
            if len(v)!=2486:continue
            n+=1
            base=dict(id=r['id'],file=r['file'],pkg=data['pkg'],name=r['name'],clean=bool(r.get('exact')))
            if base['clean']:nums.append(base)
            y=[s[1:] if s.startswith('s') and len(s)<=191 else None for s in v[:480]]
            if None not in y[:32] and len(set(y[:32]))>=4 and sum(a!=b for a,b in zip(xx[:32],y[:32]))>=4:
                strings.append(dict(**base,y=y))
    assert n==5407
    print('archived',n,'strings',len(strings),'numeric candidates',len(nums),flush=True)
    (D/'strings.json').write_text(json.dumps(dict(x=xx,rows=strings)))
    train=[-7,-5,-3,-2,-1,-.5,0,.25,.5,1,1.5,2,3,4,5,7]
    check=[-9,-6,-2.5,-.25,.125,.75,6,9]
    ordinary=[-13,-8.75,-4.25,-3.14,-1.1,-.01,.01,.1,.33,.8,1.1,2.4,3.14,8,11,15]
    edge=[-2**32,-2**31,-1000,-100,-16,-1e-10,1e-10,16,31,32,90,100,255,360,1000,2**31,2**32,2**53]
    x=train+check+ordinary+edge
    assert len(set(x))==len(x)
    results=run(nums,'math',x)
    elig=[dict(**r,y=results[r['id']]) for r in nums if r['id'] in results and sum(a!=b for a,b in zip(train,results[r['id']][:16]))>=4]
    print('eligible numeric',len(elig),flush=True)
    (D/'numbers.json').write_text(json.dumps(dict(x=x,rows=elig)))
if __name__=='__main__':prepare()
