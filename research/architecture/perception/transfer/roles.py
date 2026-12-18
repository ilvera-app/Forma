from transfer import *
from collections import Counter
import itertools
assert sha((D/'follow.md').read_bytes()).upper()==(D/'follow.sha256').read_text().strip()
verify()
def load(n):return json.loads((D/n).read_text())
mapfile=load('mapping.json')
mapping=mapfile['anonymous']
training=load('training.json')
assert fit(training)==mapping
def check(root,db):
    boot(root,db)
    import reversion
    from django.core.management import call_command
    from django.contrib.auth.models import User
    from django.db import connections
    from reversion.models import Version
    from test_app.models import TestModel as M
    call_command('migrate',interactive=False,verbosity=0)
    if not reversion.is_registered(M):reversion.register(M)
    reader=sqlite3.connect(db)
    counts={}
    log=[]
    def save(who,num,marker,payload):
        with reversion.create_revision():
            reversion.set_user(User.objects.get(pk=who))
            reversion.set_comment(marker)
            obj=M.objects.get(pk=num)
            obj.name=payload
            obj.save()
    def probe(op,mode,expected):
        a,b,m,v=op
        args=[a,M._meta.label_lower,b,m,v]
        query=[args[i] for i in mapfile['positions']]
        rows,_=snapshot(reader)
        matching=[k for k,r in rows.items() if set(map(str,query))<=set(r.values())]
        prediction,keys=decide(mapping,query,rows)
        observed=[len(matching)==1,prediction=='confirmed']
        ids=[ver.pk for ver in Version.objects.get_for_object_reference(M,b).filter(revision__user_id=a,revision__comment=m) if ver.field_dict['name']==v]
        assert expected==(len(ids)==1)
        log.append(dict(mode=mode,query=query,blind_matches=len(matching),inferred_rows=keys,native_ids=ids))
        for name,value in zip(('unique bag','mapped'),observed):
            score=counts.setdefault(mode+' '+name,Counter())
            score['correct' if value==expected else ('false' if value else 'miss')]+=1
    for j in range(24):
        a=40000+2*j
        b=a+1
        for i in [a,b]:
            M.objects.create(id=i)
            User.objects.create(id=i,username='actor-'+str(i))
        for mode in ('numeric','text'):
            args=(a,b,f'marker-{j}-{mode}',f'value-{j}-{mode}')
            other=(b,a,*args[2:]) if mode=='numeric' else (a,b,args[3],args[2])
            save(*other)
            probe(args,mode,False)
            save(*args)
            probe(args,mode,True)
    reader.close()
    connections.close_all()
    for k,c in counts.items():print(k,dict(c))
    dump('role-tests.json',log)
with tempfile.TemporaryDirectory() as td:
    app=Path(td)/'app'
    shutil.copytree(S,app,ignore=shutil.ignore_patterns('.git'))
    check(app,Path(td)/'edge.db')
assert manifest(S)==load('manifest.json')['original']
# Deliberately irrelevant extra slot. Only it is toggled on the extra calibration write.
padded=[(a+['ignored'],b) for a,b in training]+[(training[0][0]+['altered'],training[0][1])]
mp=fit(padded)
assert not mp[-1]
print('extra unrelated control produced',len(mp[-1]),'paths, preventing every confirmation')
try:fit(training[:1])
except AssertionError:print('no independent variation: fit precondition failed')
else:raise AssertionError
