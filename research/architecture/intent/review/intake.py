"""Independent requests. Private grading does not run inside the public reader process."""
from tickets import D,I,project,actual,CARD
from binding import current,proposal
from pathlib import Path
import tempfile,hashlib,random,json,sys,csv,secrets,math
from collections import Counter
sys.path.insert(0,str(I/'conditional'))
from architecture import Encoder,words,pack,decide
from check_pairs import apply,readers
from replay import cases,CODES
from native_recheck import verify_locks
from quality import seven,extra,check_locks

def require(test,reason):
    if not test:raise ValueError(reason)
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def get(path):
    return json.loads(path.read_bytes())
def put(path,data):
    with path.open('x',encoding='utf8') as out:json.dump(data,out,indent=2)
    return sha(path)
def code():
    verify_locks()
    check_locks()
    return {f:sha(D/f) for f in ('intake.py','tickets.py','protocol.md','../linked/tracvendor/trac/ticket/model.py',
        '../linked/binding.py','../conditional/paired-lock.json','../conditional/native_recheck.py',
        '../conditional/architecture.py','../assurance/features.py','../closure/kernel.py','../linked/quality.py')}
HEADER='author_code,request,exact,other_time,other_person,both_changed'.split(',')
RULE={('open',)*4:'clarify',('yes',)*4:'shared',('yes','yes','no','no'):'personal',('yes','no','no','no'):'timed'}
def split(rows,original,path):
    cohorts,matched=cases()
    exposed={tuple(words(text)) for c in [*cohorts.values(),matched] for _,text in c}
    learned={tuple(words(text)) for r in get(I/'conditional/pairs.json') for text in r[1:3]}
    seen=learned|exposed
    public=[]
    targets={}
    for row in rows:
        require(len(row)==6 and all(cell.strip() for cell in row),'incomplete private response')
        author,text,*answers=[s.strip() for s in row]
        label=RULE.get(tuple(a.lower() for a in answers))
        require(label,'unrepresented alternative, preserve and review externally')
        tokenized=tuple(words(text))
        require(tokenized and tokenized not in seen,'duplicate, archived or training text')
        seen.add(tokenized)
        uid=secrets.token_hex(16)
        targets[uid]=label
        public.append(dict(id=uid,request=text))
    require(Counter(targets.values())==dict.fromkeys(CODES,20),'need twenty of each intention')
    secrets.SystemRandom().shuffle(public)
    path.mkdir(parents=True,exist_ok=False)
    hidden=put(path/'private.json',dict(targets=targets,original=original))
    return put(path/'requests.json',dict(version=code(),answer_digest=hidden,seed=secrets.randbits(62),rows=public))

def forecast(rows):
    model=readers()
    enc=Encoder()
    out={}
    for row in rows:
        text=row['request']
        require(set(row)=={'id','request'},'unexpected input field')
        p=apply(model,*pack(enc.embed([words(text)])))
        out[row['id']]={k:decide(v[0]) for k,v in p.items()}
    return out

def predict(public,receipt):
    require(sha(public)==receipt,'wrong trial')
    trial=get(public)
    require(trial['version']==code(),'changed method')
    rows=trial['rows']
    assert len({r['id'] for r in rows})==len(rows)==80
    assigned=forecast(rows)
    with tempfile.TemporaryDirectory() as td:
        mapping,windows=project(Path(td)/'app',trial['seed'])
        found={}
        for row in rows:
            uid=row['id']
            context=dict(user=CARD['person'],project='tracker',revision=receipt,request=row['request'])
            found[uid]={}
            for k,label in assigned[uid].items():
                replies=[]
                for window in windows:
                    args=CODES[label],CARD,mapping,window
                    v=proposal(context,*args)
                    assert v['permission'] is None and not current(v,dict(context,revision='changed'),*args)
                    replies.append(v['candidate'])
                found[uid][k]=dict(scope=label,links=replies)
    return put(public.parent/'predictions.json',dict(trial=receipt,answers=found))

def measure(targets,found,windows,truth):
    result={}
    require(set(targets)==set(found),'missing request')
    for k in ('paired','plain'):
        panels=[Counter(correct=0,false=0,possible=0) for _ in range(2)]
        for uid,tag in targets.items():
            entry=found[uid][k]
            panels[0]['ambiguous' if tag=='clarify' else 'exact']+=int(entry['scope']==tag)
            for i,(link,g) in enumerate(zip(entry['links'],windows,strict=True)):
                expected=[]
                for ref in g:
                    row=truth[ref]
                    if tag=='clarify':continue
                    fields=['file','reference','body']
                    if tag!='shared':fields.append('person')
                    if tag=='timed':fields.append('instant')
                    if all(row[f]==CARD[f] for f in fields):expected.append(ref)
                counts=panels[int(i>=7)]
                counts['possible']+=len(expected)==1
                if link is not None:counts['correct' if expected==[link] else 'false']+=1
        require(panels[0]['possible']==120 and panels[1]['possible']==180,'incomplete control set')
        result[k]=dict(original=panels[0],stress=panels[1],numbers_only=seven(panels[0]) and extra(panels[1]))
    return result

def grade(path,receipt,prediction):
    public=path/'requests.json'
    private=path/'private.json'
    forecast_file=path/'predictions.json'
    require(sha(public)==receipt and sha(forecast_file)==prediction,'wrong frozen input')
    trial=get(public)
    require(sha(private)==trial['answer_digest'] and code()==trial['version'],'changed record')
    result=get(forecast_file)
    require(result['trial']==receipt,'wrong answers')
    targets=get(private)['targets']
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'app'
        mapping,windows=project(root,trial['seed'])
        truth=actual(root,windows)
        for g in windows:
            for i,row in g.items():assert {k:row[c] for k,c in mapping.items()}==truth[i]
        scores=measure(targets,result['answers'],windows,truth)
    return dict(primary='paired',scores=scores,independent_review_required=True,release=False)

if __name__=='__main__':
    assert __debug__
    mode,*args=sys.argv[1:]
    if mode=='freeze':
        source,path=map(Path,args)
        with source.open(encoding='utf-8-sig',newline='') as f:header,*rows=list(csv.reader(f))
        require(header==HEADER,'incorrect form')
        print(split(rows,sha(source),path))
    elif mode=='predict':print(predict(Path(args[0]),args[1]))
    elif mode=='grade':print(json.dumps(grade(Path(args[0]),*args[1:]),indent=2))
    else:raise ValueError('freeze, predict or grade')
