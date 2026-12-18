"""Separate retrospective correctness study. Never use pair identity as a prediction feature."""
from inputs import D,RAW,sha,FILES,pull
from opinion import Opinion,key
from partition import norm
from isolate import Guest,unsupported
from checks_data import download
import gzip,json,sys,ast,re,warnings
from collections import Counter,defaultdict
import numpy as np

def load(p):
    return json.loads((D/p).read_bytes())

def inputs():
    FILES['code']=['eval/correctness-alignment.jsonl.gz']
    assert pull('code')['correctness-alignment.jsonl.gz']=='0e3cca58bcccd42b3d89ee1f822f4b404a9ae1dd7bb3151b3519fa82240aacfb'
    download('HumanEval.jsonl.gz','https://raw.githubusercontent.com/openai/human-eval/b9453e8f1865df0a0057a1383767caa400acfbcf/data/HumanEval.jsonl.gz','b796127e635a67f93fb35c04f4cb03cf06f38c8072ee7cee8833d7bee06979ef')
    download('mbpp.jsonl','https://raw.githubusercontent.com/google-research/google-research/f82046ba5aabbbb427dbfd38a254d26bff08b533/mbpp/mbpp.jsonl','ccf64ceae9c5403bf50a044cb6d505bfd2a2963ee58338ba268fd65beab92a9f')
    rows=[]
    answer={}
    for i,r in enumerate(map(json.loads,gzip.open(RAW/'correctness-alignment.jsonl.gz'))):
        x={k:r[k] for k in ('task_id','instruction','choices')}
        x['id']=key([i,x])
        rows.append(x)
        answer[x['id']]=r['gt_choice']
    assert len(rows)==len(answer)==660 and set(answer.values())=={0,1}
    assert set(Counter(r['task_id'] for r in rows).values())=={2}
    for path,content in [('transfer-x.json',rows),('transfer-y.json',answer)]:
        with (RAW/path).open('x') as out:json.dump(content,out)

def lock():
    return {f:sha(D/f) for f in ('transfer.md','transfer.py','locked.json','model.json','opinion.py',
       'preference.py','inputs.py','isolate.py','partition.py','raw/learn.json','raw/transfer-x.json',
       'raw/transfer-y.json','raw/correctness-alignment.jsonl.gz','raw/HumanEval.jsonl.gz','raw/mbpp.jsonl','raw/runtime/python.wasm')}

def examples():
    yield from ((x['task_id'],x) for x in map(json.loads,gzip.open(RAW/'HumanEval.jsonl.gz')))
    with (RAW/'mbpp.jsonl').open('rb') as f:
        yield from (('Mbpp/'+str(x['task_id']),x) for x in map(json.loads,f))

def suite(row,base):
    prompt=row['instruction']
    if 'entry_point' in base:
        name=base['entry_point']
        if 'def '+name+'(' not in prompt:return None
        return base['prompt']+base['canonical_solution'],'from code import '+name,base['test']+'\ncheck('+name+')'
    # Refuse a changed example. Some new briefs change argument types.
    if base['test_list'][0] not in prompt:return None
    tests='\n'.join(base['test_list'])
    call=re.match(r'assert\s+([a-zA-Z_]\w*)\s*\(',base['test_list'][0])
    if not call:return None
    return base['code'],base['test_setup_code']+'\nfrom code import '+call[1],tests

def parse(src):
    try:ast.parse(src)
    except (ValueError,SyntaxError):return 0
    return 1

def screen(row,base,guest,reference):
    request=suite(row,base)
    if not request:return 'interface',[]
    ref,setup,tests=request
    programs=row['choices']
    if any(unsupported(src) for src in [ref,setup,tests,*programs]):return 'unsupported',[]
    tag=key(request)
    if tag not in reference:reference[tag]=guest.check(ref,setup,tests)
    if reference[tag]!='pass':return 'invalid_reference',[]
    results=[guest.check(source,setup,tests) for source in programs]
    if set(results)-{'pass','fail'}:return 'incomplete',results
    return 'compared',results

def predict():
    warnings.filterwarnings('ignore',category=SyntaxWarning)
    prior=Opinion()
    base=dict(examples())
    train=load('raw/learn.json')['code']
    seen={norm(item[k]) for item in train for k in ('prompt','a','b')}
    earlier={norm(item[k]) for item in load('raw/unmarked.json') if item['kind']=='code' for k in ('prompt','a','b')}
    guest=Guest()
    records=[]
    reference={}
    for i,r in enumerate(load('raw/transfer-x.json')):
        task=r['task_id']
        a,b=r['choices']
        message=r['instruction']
        signals={norm(s) for s in [a,b,message]}
        margin=prior.compare('code',a,b,message)['margin']
        rev=prior.compare('code',b,a,message)['margin']
        assert abs(margin+rev)<1e-8
        status,cases=screen(r,base[task],guest,reference)
        records.append(dict(id=r['id'],task=task,overlap=bool(seen&signals),previous=bool(earlier&signals),
            scores=dict(model=margin,longer=len(a)-len(b),shorter=len(b)-len(a),parse=parse(a)-parse(b)),
            status=status,outcomes=cases))
        if i%80==0:print(i,flush=True)
    data=dict(records=records,references=len(reference),inputs=sha(D/'transfer-lock.json'))
    file=D/'transfer-predictions.json'
    if file.exists():assert data==load(file)
    else:
        with file.open('x') as f:json.dump(data,f,indent=1)
    proof=D/'transfer-digest.txt'
    if proof.exists():assert proof.read_text()==sha(file)
    else:proof.write_text(sha(file))
    print(len(records),sha(file),flush=True)

def decision(row,k):
    val=row['scores'][k]
    prior=None if abs(val)<1e-9 else int(val<0)
    if row['status']!='compared':return prior,None,0
    outcomes=row['outcomes']
    passing=[i for i,v in enumerate(outcomes) if v=='pass']
    full=prior if len(passing)==2 else passing[0] if passing else None
    if prior is not None and outcomes[prior]=='pass':
        saved=1
        fast=prior
    else:
        saved=0
        fast=passing[0] if len(passing)==1 else None
    assert fast==full
    return prior,fast,saved

def grade():
    assert sha(D/'transfer-predictions.json')==(D/'transfer-digest.txt').read_text()
    predictions=load('transfer-predictions.json')
    assert predictions['inputs']==sha(D/'transfer-lock.json')
    rows=predictions['records']
    assert len(rows)==660 and [r['id'] for r in rows]==[x['id'] for x in load('raw/transfer-x.json')]
    answers=load('raw/transfer-y.json')
    def summarize(data):
        scores={}
        for k in rows[0]['scores']:
            c=Counter()
            for row in data:
                p,x,saved=decision(row,k)
                y=answers[row['id']]
                before=.5 if p is None else int(p==y)
                c['before']+=before
                c['saved']+=saved
                c['forced']+=before if x is None else int(x==y)
                if x is not None:
                    c['selected']+=1
                    c['correct']+=int(x==y)
                    c['changed']+=int(x!=p)
                    c['wrong']+=int(x!=y)
                    c['prior_selected']+=before
                    c['improved']+=int(x==y and p!=y)
                    c['harmed']+=int(x!=y and p==y)
            if c['selected']:c['rate']=c['correct']/c['selected']
            scores[k]=c
        return dict(n=len(data),tasks=len({r['task'] for r in data}),scores=scores)
    def filtered(**where):
        return [r for r in rows if all(r[x]==v for x,v in where.items())]
    compared=filtered(status='compared')
    by_task=defaultdict(list)
    for r in rows:by_task[r['task']].append(r)
    samples=np.array([[s['correct'],s['selected'],s['forced']-s['before'],len(v)] for v in by_task.values()
                      for s in [summarize(v)['scores']['model']]])
    rng=np.random.default_rng(34941)
    boot=samples[rng.integers(len(samples),size=(5000,len(samples)))].sum(1)
    ci=np.quantile(boot[:,::2]/boot[:,1::2],[.025,.975],axis=0).T.tolist()
    result=dict(tasks=len(by_task),training_overlap=len(filtered(overlap=True)),earlier_overlap=len(filtered(previous=True)),
                references=predictions['references'],exhaustive_pair_calls=len(compared)*2,
                coverage=Counter(r['status'] for r in rows),all=summarize(rows),compared=summarize(compared),
                disjoint=summarize(filtered(overlap=False,previous=False)),
                by_pass_count={str(i):summarize([r for r in compared if r['outcomes'].count('pass')==i]) for i in range(3)},
                by_family={k:summarize([r for r in rows if r['task'].startswith(k+'/')]) for k in ('Mbpp','HumanEval')},
                ci=dict(selected_accuracy=ci[0],forced_difference=ci[1]),release=False)
    print(result['coverage'],result['all'],ci)
    out=D/'transfer-results.json'
    if out.exists():assert load(out)==result
    else:out.write_text(json.dumps(result,indent=2))

if __name__=='__main__':
    assert __debug__
    if sys.argv[1]=='prepare':
        inputs()
        with (D/'transfer-lock.json').open('x') as f:json.dump(lock(),f,indent=2)
    else:
        assert lock()==load('transfer-lock.json')
        if sys.argv[1]=='predict':predict()
        elif sys.argv[1]=='grade':grade()
        else:raise ValueError('prepare, predict or grade')
