"""Prospective companion to the original intake. Only grade() can load a private key."""
from machine import (ROOT,CACHE,Path,sha,load,json,I,put,Assistant,SCOPE,CODE,sys,hashbytes,re,words)
from collections import Counter
import tempfile
sys.path.insert(0,str(I/'review'))
from tickets import project,actual,CARD
from binding import current,proposal
TRIAL=ROOT/'ticket-study-lock.json'
def ensure(value,msg):
    if not value:raise ValueError(msg)
def procedure():
    files=('ticket-study.md','ticket_candidate.py','machine.py','supply.py','../releases.py',
        'settlement.py','agreement.py','anchor-lock.json','view-trained-plain.json','view-trained-paired.json',
        'raw/entailment/sources.json','../../intent/relations/encoder/hashes.txt','participant/request.html',
        '../../intent/contract.md','../../intent/review/protocol.md','../../intent/review/tickets.py',
        '../../intent/linked/binding.py','../../intent/review/intake.py','../../intent/linked/quality.py')
    return {f:sha(ROOT/f)for f in files}
def freeze():
    from intake import code
    put(TRIAL,dict(version=code(),candidate=procedure(),authority=None))
    print('companion lock',sha(TRIAL),flush=True)
def method(key):
    ensure(sha(TRIAL)==key,'wrong method')
    p=load(TRIAL)
    ensure(procedure()==p['candidate'],'changed candidate')
    for f,d in p['version'].items():ensure(sha(I/'review'/f)==d,'changed original intake')
    return p
def visible(path,request_hash,method_hash):
    plan=method(method_hash)
    ensure(sha(path)==request_hash,'wrong case batch')
    x=load(path)
    ensure(set(x)=={'version','answer_digest','seed','rows'}and x['version']==plan['version'],'unexpected trial input')
    ensure(isinstance(x['answer_digest'],str)and re.fullmatch('[a-f0-9]{64}',x['answer_digest']),'bad commitment')
    ensure(type(x['seed'])is int and 0<=x['seed']<2**62,'bad seed')
    ensure(type(x['rows'])is list and len(x['rows'])==80,'unbalanced study size')
    seen=set();texts=set()
    for r in x['rows']:
        ensure(type(r)is dict and set(r)=={'id','request'},'unexpected fields')
        ensure(type(r['id'])is str and re.fullmatch('[a-f0-9]{32}',r['id']) and r['id']not in seen,'missing or duplicate ID')
        seen.add(r['id'])
        ensure(isinstance(r['request'],str) and r['request'].strip(),'empty request')
        ts=tuple(words(r['request']))
        ensure(ts and ts not in texts,'duplicate text')
        texts.add(ts)
    return x
def decide(reader,text):
    try:return reader.ask(text)
    except ValueError as exc:
        if str(exc)not in ('empty request','unsupported request','overlength'):raise
        return dict(scope='clarify',code=0,reason=str(exc),permission=None)
def use(row,obs,columns,windows,trial):
    text=row['request']
    scope=obs['scope']
    ensure(obs['permission']is None and obs['code']==CODE[SCOPE.index(scope)],'inconsistent proposal')
    context=dict(user=CARD['person'],project='tracker',revision=trial,request=text)
    found=[]
    for group in windows:
        args=(obs['code'],CARD,columns,group)
        decision=proposal(context,*args)
        ensure(decision['permission']is None and not current(decision,dict(context,revision='changed'),*args),'stale decision')
        ensure(current(decision,context,*args),'unbound proposal')
        found.append(decision['candidate'])
    ensure(len(found)==15,'wrong windows')
    return dict(observation=obs,text=hashbytes(text.encode()),scope=scope,links=found,permission=None)
def predict(path,trial,method_hash):
    x=visible(path,trial,method_hash)
    reader=Assistant()
    out={}
    with tempfile.TemporaryDirectory()as name:
        columns,windows=project(Path(name)/'storage',x['seed'])
        for row in x['rows']:
            v=decide(reader,row['request'])
            out[row['id']]=use(row,v,columns,windows,trial)
    dest=path.parent/'settled-candidate.json'
    put(dest,dict(trial=trial,method=method_hash,observations=out,permission=None))
    return sha(dest)
def measure(targets,answers,windows,records):
    ensure(set(targets)==set(answers),'cases differ')
    ensure(Counter(targets.values())==dict.fromkeys(SCOPE,20),'wrong groups')
    stats=[Counter(correct=0,false=0,possible=0)for _ in range(2)]
    unsupported=0
    for uid,y in targets.items():
        row=answers[uid]
        unsupported+=int('reason'in row['observation'])
        stats[0]['ambiguous' if y=='clarify'else 'exact']+=int(row['scope']==y)
        for i,(reported,window) in enumerate(zip(row['links'],windows,strict=True)):
            keep=[]
            for key in window:
                item=records[key]
                if not all(item[f]==CARD[f] for f in ('body','file','reference')):continue
                if y=='clarify' or y!='shared'and item['person']!=CARD['person']:continue
                if y=='timed'and item['instant']!=CARD['instant']:continue
                keep.append(key)
            dst=stats[int(i>=7)]
            dst['possible']+=int(len(keep)==1)
            if reported is not None:dst['correct'if [reported]==keep else 'false']+=1
    from quality import seven,extra
    ensure(stats[0]['possible']==120 and stats[1]['possible']==180,'incomplete positives')
    return dict(seven=dict(stats[0]),stress=dict(stats[1]),unsupported=unsupported,
          numbers_only=bool(seven(stats[0]) and extra(stats[1])),review_required=True,permission=None,release=False)
def grade(folder,trial,method_hash,old_hash,new_hash):
    x=visible(folder/'requests.json',trial,method_hash)
    path=folder/'settled-candidate.json'
    ensure(sha(path)==new_hash and sha(folder/'predictions.json')==old_hash,'both predictions must be locked')
    from intake import grade as original
    report=original(folder,trial,old_hash)
    ensure(sha(folder/'private.json')==x['answer_digest'],'changed grading key')
    hidden=load(folder/'private.json')
    saved=load(path)
    ensure(saved['trial']==trial and saved['method']==method_hash and saved['permission']is None,'changed scope')
    answers=saved['observations']
    with tempfile.TemporaryDirectory()as name:
        root=Path(name)/'storage'
        columns,windows=project(root,x['seed'])
        for row in x['rows']:
            decision=answers[row['id']]
            ensure(decision==use(row,decision['observation'],columns,windows,trial),'changed binding')
        truth=actual(root,windows)
        for window in windows:
            for uid,fields in window.items():ensure({k:fields[v]for k,v in columns.items()}==truth[uid],'cross-check')
        score=measure(hidden['targets'],answers,windows,truth)
    return dict(primary=report,companion=score,release=False,permission=None)
if __name__=='__main__':
    assert __debug__
    stage,*args=sys.argv[1:]
    if stage=='freeze':freeze()
    elif stage=='predict':print(predict(Path(args[0]),*args[1:]))
    elif stage=='grade':print(json.dumps(grade(Path(args[0]),*args[1:]),indent=2))
    else:raise ValueError(stage)
