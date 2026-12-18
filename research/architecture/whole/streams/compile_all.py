"""Keep provisional programs and exact checked programs separate, even when both compile."""
from backend import *
from trial import output,evaluated
from native import verify,record
from proof import compare,quotient,stored
from seal import check_blind
import psutil

def evidence(name):
    grade=load(evaluated(name))
    initial=load(output(name))
    observations=verify(name)
    link=grade['link']
    require(sha(output(name))==link['forecast']and sha(record(name))==link['source'],'wrong observations')
    require(sha(D/'proof.py')==link['checker']and sha(D/'machine.py')==link['model'],'changed reference checker')
    blind=initial['blind']['program']
    candidates={}if blind is None else {'blind':Machine.parse(blind)}
    accepted=None
    if observations['status']=='closed':
        require(grade['proof']==sha(stored(name)),'missing state proof')
        q=quotient(name)
        if 'record'in grade['teacher']['revision']:
            proposal=grade['teacher']['revision']['record']['program']
            if proposal is not None:candidates['revision']=Machine.parse(proposal)
        for k,m in candidates.items():
            match=compare(m,q)is not None
            require(match==grade['grade'][k]['exact'],'different equation result')
            if match and accepted is None:accepted=k
    return accepted,candidates

def environment():
    return dict(binary=compiler(),runtime=versions(),graph=sha(D/'machine.py'),program=sha(D/'compile_all.py'),
                contract=sha(D/'editing.md'),evaluated=sha(D/'results.json'),freeze=sha(D/'reader-lock.json'))

def certify():
    check_blind()
    result={}
    for name in DEV+HELD+LIMIT:
        selected,compiled=evidence(name)
        rows={}
        for tag,m in compiled.items():
            before=time.perf_counter()
            c=Native(m)
            checks=c.verify()
            rows[tag]=dict(digest=c.fingerprint,trace=c.trace,tests=checks,
                table_bytes=len(m)*(len(m.samples)+2)+256,states=len(m),
                classes=len(m.samples),right=tag==selected)
        result[name]=dict(measured=selected,programs=rows,initial=sha(output(name)),evidence=sha(evaluated(name)))
        print(name,selected,{k:r['states']for k,r in rows.items()},flush=True)
    entry=D/'compiled.json'
    put(entry,dict(tests=result,provenance=environment()))
    print('compiled',sha(entry),'peak',psutil.Process().memory_info().peak_wset/2**20,flush=True)
def load_checked(name):
    entry=load(D/'compiled.json')
    require(entry['provenance']==environment(),'runtime changed')
    record=entry['tests'][name]
    require(record['initial']==sha(output(name)) and record['evidence']==sha(evaluated(name)),'grade identity')
    version=record['measured']
    if version is None:raise ValueError('no certified representation')
    if version=='blind':obj=load(output(name))['blind']['program']
    elif version=='revision':obj=load(evaluated(name))['teacher']['revision']['record']['program']
    else:raise ValueError('unrecognized source')
    m=Machine.parse(obj)
    builder=Native(m)
    proved=record['programs'][version]
    require(builder.trace==proved['trace']and builder.fingerprint==proved['digest'],'changed artifact')
    builder.verify(False)
    return builder

if __name__=='__main__':
    assert __debug__
    certify()
