from harness import *
import subprocess,sqlite3,time
from observer import snapshot,fit,decide,opaque
sys.path.insert(0,str(D.parents[1]/'foundation'))
from core import Node,World,Reject
assert __debug__
def dump(name,x):(D/name).write_text(json.dumps(x,indent=1),encoding='utf8')
def verify():
    for src,dig in [('observer.py','observer'),('protocol.md','protocol'),('cases.md','cases')]:
        assert sha((D/src).read_bytes()).upper()==(D/(dig+'.sha256')).read_text().strip()
    commit=subprocess.check_output(['git','-C',S,'rev-parse','HEAD'],text=True).strip()
    assert commit=='206ba33f0132bd6810b5ebc2468c23545ddd9f66'
    assert not subprocess.check_output(['git','-C',S,'status','--porcelain'])
    return commit

def exercise(app,db,commit):
    boot(app,db)
    import reversion
    from django.core.management import call_command
    from django.contrib.auth.models import User
    from django.db import transaction,connections
    from reversion.models import Version
    from test_app.models import TestModel,TestModelRelated
    call_command('migrate',interactive=False,verbosity=0)
    kinds=[TestModel,TestModelRelated]
    for m in kinds:
        if not reversion.is_registered(m):reversion.register(m)
    labels=[m._meta.label_lower for m in kinds]
    lookup=dict(zip(labels,kinds))
    people={x:User.objects.create(id=x,username='actor-'+str(x)) for x in (7301,8402,9513,10624)}
    rng=random.Random(631210)
    order=rng.sample(range(5),5)
    def opaque_inputs(op):return [op[i] for i in order]
    def write(op):
        who,kind,num,tag,value=op
        with reversion.create_revision():
            reversion.set_user(people[who])
            reversion.set_comment(tag)
            obj=lookup[kind].objects.get(pk=num)
            obj.name=value
            obj.save()
    def new_targets(*numbers):
        for m in kinds:
            for i in numbers:m.objects.create(pk=i,name='Before')
    def native(op):
        who,kind,num,tag,value=op
        found=Version.objects.get_for_object_reference(lookup[kind],num).filter(revision__user_id=who,revision__comment=tag)
        return [v.pk for v in found if v.field_dict['name']==value]
    reader=sqlite3.connect(db)
    samples=[]
    vocab={}
    def capture(links=True):
        rows,dictionary=snapshot(reader,links)
        vocab.update(dictionary)
        return rows
    new_targets(12001,12002)
    a=[7301,labels[0],12001,'edit-A','alpha']
    b=[8402,labels[1],12002,'edit-B','beta']
    for j in range(-1,5):
        op=a.copy()
        if j>=0:op[j]=b[j]
        pre=capture()
        write(op)
        post=capture()
        samples.append((opaque_inputs(op),{k:v for k,v in post.items() if k not in pre}))
    mapping=fit(samples)
    dump('training.json',samples)
    dump('mapping.json',dict(positions=order,anonymous=mapping,decoded=[[vocab[col] for col in cols] for cols in mapping]))
    print('observed paths per supplied control',list(map(len,mapping)),flush=True)
    hand=json.loads((D.parent/'audit/handoff.json').read_text())
    # No gate or action can use the match. The client sees a candidate or explicit uncertainty.
    nodes=[Node('source',param='intent'),Node('source',param='observed'),Node('source',param='model'),Node('source',param='observed'),Node('source',param='observed'),Node('tuple',(0,1,2,3,4))]
    w=World(nodes,{0:hand['request'],1:commit,2:None,3:None,4:stamp(mapping)})
    receipts=[]
    truth=[]
    def record(label,index,op,links=True,group='frozen'):
        rows=capture(links)
        query=opaque_inputs(op)
        status,hits=decide(mapping,query,rows)
        bag=set(str(v) for v in query)
        flat=any(bag<=set(row.values()) for row in rows.values())
        presence=bag<={v for row in rows.values() for v in row.values()}
        broken=decide(mapping,query,capture(False))[0]=='confirmed'
        decision='one matching history candidate' if status=='confirmed' else 'unresolved'
        support=stamp([query,rows])
        w.commit(w.propose([(2,decision),(3,support)],'observe '+str(index)+' '+label))
        assert w.values[5][2]==decision
        log=dict(batch=index,case=label,group=group,query=query,revision=w.revision,
            result=w.values[5][2],support=support,hits=hits,presence=presence,one_row=flat,
            no_links=broken,scoped=links,matching_rows={k:rows[k] for k in hits})
        receipts.append(log)
        # Native answers join the scoring log only after the learner has responded.
        ids=native(op)
        truth.append(dict(ids=ids,expected=links and len(ids)==1))
    # Seeded fresh accounts are disjoint from calibration accounts.
    for batch in range(12):
        left,right=rng.sample([9513,10624],2)
        kind,other=rng.sample(labels,2)
        num=30000+batch*10
        new_targets(num,num+1)
        op=[left,kind,num,'save-'+str(batch),'plain & text '+str(batch)]
        alt=[right,other,num+1,'other-'+str(batch),'alternative '+str(batch)]
        def probe(name,links=True):record(name,batch,op,links)
        probe('absent')
        with transaction.atomic():
            write(op)
            transaction.set_rollback(True)
        probe('rolled back')
        for j,label in enumerate(['other account','other type','other object','other marker','other text']):
            x=op.copy()
            x[j]=alt[j]
            write(x)
            probe(label)
        probe('mixture')
        m=lookup[kind]
        previous=m.objects.get(pk=num).name
        write(op)
        probe('lost reply')
        probe('scope unavailable',False)
        x=op.copy()
        x[0],x[3],x[4]=right,alt[3],'peer '+str(batch)
        write(x)
        probe('later peer')
        affected=m.objects.filter(pk=num,name=previous).update(name='stale proposal')
        assert affected==0 and m.objects.get(pk=num).name==x[4]
        write(op)
        probe('duplicate')
        ids=native(op)
        assert len(ids)==2
        Version.objects.get(pk=ids[0]).delete()
        probe('one remaining')
        Version.objects.get(pk=ids[1]).delete()
        probe('receipt deleted')
        assert m.objects.get(pk=num).name==op[4]
        reopened=World.load(w.dump())
        assert reopened.values==w.values
        w=reopened
    print('finished',len(receipts),'frozen evaluations',flush=True)
    num=90001
    new_targets(num)
    obj=[9513,labels[0],num,'edge-1','{"key":"value"}']
    write(obj)
    record('structured-looking text',99,obj,True,'stress')
    obj[3:]=['edge-2','repeat']
    write(obj)
    write([9513,labels[1],num,'edge-2','repeat'])
    record('same id in two types',99,obj,True,'stress')
    Version.objects.filter(pk=native(obj)[0]).update(object_repr='Different display name')
    record('display name changed',99,obj,True,'stress')
    record('no new attempt',99,obj,True,'stress')
    w.commit(w.propose([(2,None),(3,None)],'retire observation before sandbox cleanup'))
    dump('predictions.json',receipts)
    dump('grade.json',truth)
    (D/'history.json').write_text(w.dump())
    reader.close()
    connections.close_all()

def main():
    before=manifest(S)
    t=time.perf_counter()
    commit=verify()
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'app'
        shutil.copytree(S,root,ignore=shutil.ignore_patterns('.git'))
        assert manifest(root)==before
        exercise(root,Path(td)/'case.sqlite',commit)
        assert manifest(root)==before
    assert not root.exists() and manifest(S)==before
    dump('manifest.json',dict(original=before,commit=commit,seconds=time.perf_counter()-t))
    print(len(before),'original files intact, disposable database and checkout discarded',flush=True)
if __name__=='__main__':main()
