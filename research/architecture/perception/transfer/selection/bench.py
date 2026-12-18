from pathlib import Path
import sys,time,json,datetime,random,tempfile,shutil,sqlite3
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from transfer import verify
from harness import S,boot,manifest,sha
from observer import snapshot,decide,opaque
from select_inputs import infer,match
def checked():
    assert __debug__
    for filename,digest in [('protocol.md','protocol'),('select_inputs.py','selector')]:
        assert sha((D/filename).read_bytes()).upper()==(D/(digest+'.sha256')).read_text().strip()
    verify()
def exercise(root,path):
    boot(root,path)
    import reversion
    from django.core.management import call_command
    from django.contrib.auth.models import User
    from django.db import connections
    from reversion.models import Version,Revision
    from test_app.models import TestModel,TestModelRelated
    call_command('migrate',interactive=False,verbosity=0)
    kinds=[TestModel,TestModelRelated]
    for m in kinds:
        if not reversion.is_registered(m):reversion.register(m)
    types={m._meta.label_lower:m for m in kinds}
    labels=list(types)
    people={i:User.objects.create(id=i,username='writer-'+str(i)) for i in [71111,82222,93333,104444]}
    reader=sqlite3.connect(path)
    ref=json.loads((D.parent/'mapping.json').read_text())
    known=dict(zip(ref['positions'],ref['anonymous']))
    def save(op,when=None,absent=False):
        user,typ,num,msg,value=op
        with reversion.create_revision():
            if not absent:reversion.set_user(people[user])
            reversion.set_comment(msg)
            if when:reversion.set_date_created(datetime.datetime.fromisoformat(when).replace(tzinfo=datetime.timezone.utc))
            obj=types[typ].objects.get(pk=num)
            obj.name=value
            obj.save()
    def truth(op):
        user,typ,num,msg,value=op
        ids=[v.pk for v in Version.objects.get_for_object_reference(types[typ],num).filter(
              revision__user_id=user,revision__comment=msg) if v.field_dict['name']==value]
        return sorted(opaque(['reversion_version',i]) for i in ids)
    runs=[]
    for ix in range(24):
        rng=random.Random(131207+ix)
        regime=['ordinary','locked','stored','missing'][ix//6]
        width=[2,4,8][ix%3]
        Revision.objects.all().delete()
        for m in kinds:
            m.objects.all().delete()
            for pk in [22111,33222,44333,55444]:m.objects.create(pk=pk)
        low=[71111,labels[0],22111,'calibration A','alpha']
        high=[82222,labels[1],33222,'calibration B','beta']
        pairs=list(zip(low,high))
        slots=rng.sample(range(64),64)
        real=slots[:5]
        logtime=slots[5]
        domains=[('idle '+str(j),'idle '+str(j) if j%3==0 else 'active '+str(j)) for j in range(64)]
        times=('2022-01-03 04:05:06','2023-02-04 05:06:07')
        domains[logtime]=times
        for i,k in enumerate(real):
            domains[k]=pairs[i]
            for z in range(width-1):domains[slots[6+i*(width-1)+z]]=pairs[i]
        memory={}
        def ask(mask):
            if mask in memory:return memory[mask]
            x=[pair[bit] for pair,bit in zip(domains,mask,strict=True)]
            if regime=='locked':x[slots[6]]=x[real[0]]
            before=snapshot(reader)[0]
            save([x[j] for j in real],x[logtime] if regime=='stored' else None,regime=='missing')
            after=snapshot(reader)[0]
            rows={k:after[k] for k in after.keys()-before.keys()}
            memory[mask]=(x,rows)
            return x,rows
        strategies={}
        strategies['adaptive']=infer(ask,64,'adaptive')
        strategies['passive']=infer(ask,64,'passive')
        strategies['coding']=infer(ask,64,'coding')
        strategies['random']=infer(ask,64,'random',random.Random(1312070+ix),strategies['adaptive'][1])
        strategies['supplied']=({j:known[i] for i,j in enumerate(real)},0)
        anchor=[93333,labels[ix%2],44333,'request '+str(ix),'draft '+str(ix)]
        other=[104444,labels[1-ix%2],55444,'other '+str(ix),'revision '+str(ix)]
        fields=['ignored '+str(i) for i in range(64)]
        for k,v in zip(real,anchor):fields[k]=v
        fields[logtime]='2024-05-01 01:01:01'
        tests=[]
        def grade(name,empty=False,links=True):
            rows=snapshot(reader,links)[0]
            obs=fields.copy()
            if empty:obs[real[0]]=None
            predictions={method:sorted(match(mapping,obs,rows,decide)) for method,(mapping,_) in strategies.items()}
            native=truth(anchor)
            expected=bool(links and not empty and len(native)==1)
            tests.append(dict(case=name,native=native,eligible=expected,predictions=predictions))
        for i,name in enumerate(['actor','type','target','marker','payload']):
            x=anchor.copy()
            x[i]=other[i]
            save(x)
            grade('wrong '+name)
        save(anchor,'2025-01-01 11:22:33')
        grade('historical')
        grade('actor unavailable',True)
        grade('links unavailable',links=False)
        save([*anchor[:3],other[3],other[4]])
        grade('later edit')
        save(anchor,'2025-02-02 12:34:56')
        grade('duplicate')
        runs.append(dict(batch=ix,regime=regime,positions=real,logged=logtime,width=width,
                   observations=len(memory),asks=[''.join(map(str,m)) for m in memory],
                   policies={k:dict(picks=sorted(v),calls=n) for k,(v,n) in strategies.items()},tests=tests))
        if ix%6==5:print('completed',regime,flush=True)
    reader.close()
    connections.close_all()
    return runs
if __name__=='__main__':
    checked()
    t=time.perf_counter()
    before=manifest(S)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'app'
        shutil.copytree(S,root,ignore=shutil.ignore_patterns('.git'))
        assert manifest(root)==before
        results=exercise(root,Path(td)/'experiments.db')
        assert manifest(root)==before
    assert not root.exists() and manifest(S)==before
    checked()
    (D/'runs.json').write_text(json.dumps(results,indent=1))
    print('files intact',len(before),'seconds',round(time.perf_counter()-t,2))
