"""Use a frozen general-purpose structured reader to propose queries against earlier observations."""
from ancestry import *
import time,statistics
from collections import Counter
T0=time.perf_counter_ns()
sys.path.insert(0,str(R.parent/'program'))
from portable import Compact
from witness import parse,clean,value,certificate,Physical
from records import signature
import psutil
PROGRAM=R.parent/'program'
PROPOSALS=read(R/'proposals.json')
CASES=list(PROPOSALS['files'])
DATA=RAW/'actions'
HEADER=['revision','template','access','availability']
ORDER=[3,2,0,1]
FORMS=[
    'What is the template when revision is {s} and access is opened?',
    'Which template was opened in {s}?',
    'In revision {s}, which template was not opened?',
    'How many templates have access opened in revision {s}?',
    'Which template is missing for revision {s}?',
    'What is the access for template {x} in revision {s}?',
    'Show the template with availability present and access skipped in {s}.',
    'How many templates are present in {s}?',
]
def cases():
    rows=[]
    for i,name in enumerate(CASES):
        path=DATA/(name+'.json')
        ensure(sha(path)==PROPOSALS['files'][name],'unbound observation')
        rec=read(path)
        view=rec['state'];reads=rec['trace']['reads']
        start=len(rows)
        for k in view['catalog']:
            exists=k in view['inputs']
            success=exists and reads.get('file|'+k)==view['inputs'][k]
            rows.append([name,k,'opened' if success else 'skipped','present' if exists else 'missing'])
        if not i:
            original=read(M/'handoff.json')
            for j,wording in enumerate([original['goal'],original['pending']['next']]):
                yield name,'raw'+str(j),wording,list(rows)
        for j,form in enumerate(FORMS):
            yield name,'f'+str(j),form.format(s=name,x=rows[start][1]),list(rows)
def relation(rows,order):
    return dict(header=[HEADER[i]for i in order],rows=[[row[i]for i in order]for row in rows],types=['text']*4)
def align(plan,order):
    return dict(sel=order[plan['sel']],agg=plan['agg'],conds=[[order[c],op,v]for c,op,v in plan['conds']])
def pins():
    return dict(program=sha(PROGRAM/'portable.json'),audit=sha(PROGRAM/'portable-check.json'),
            reader=sha(PROGRAM/'portable.py'),source=sha(R/'proposals.json'),protocol=sha(R/'questions.md'),
            scorer=sha(R/'questions.py'),witness=sha(PROGRAM/'witness.py'),manifest=sha(R/'lineage.json'))
def forecast():
    save(R/'reader-lock.json',pins())
    compact=Compact()
    startup=(time.perf_counter_ns()-T0)/1.e6
    logs=[];cost=[]
    for project,key,wording,rows in cases():
        record=dict(project=project,key=key,wording=wording,inputs=stamp(rows),version=compact.version)
        for option,order in [('base',list(range(4))),('moved',ORDER)]:
            table=relation(rows,order)
            start=time.perf_counter_ns()
            candidates=compact.predict(wording,table)
            cost.append((time.perf_counter_ns()-start)/1.e6)
            record[option]=[dict(plan=align(v['plan'],order),p=v['probability'])for v in candidates]
        logs.append(record)
    save(RAW/'questions.json',logs)
    save(R/'reader-predictions.json',dict(records=sha(RAW/'questions.json'),lock=sha(R/'reader-lock.json'),n=len(logs)))
    timing=dict(startup_ms=startup,p50_ms=statistics.median(cost),p95_ms=sorted(cost)[math_index(len(cost),.95)],
                worst_ms=max(cost),n=len(cost),process_peak_mib=psutil.Process().memory_info().peak_wset/2**20)
    if not (R/'reader-cost.json').exists():save(R/'reader-cost.json',timing)
    print(len(logs),timing)
def math_index(n,frac):
    import math
    return math.ceil(n*frac)-1

def reference(name,key,rows):
    first=next(row[1] for row in rows if row[0]==name)
    if key.startswith('raw'):return dict(sel=1,agg=0,conds=[[2,0,'opened']])
    field,op,terms=[
        (1,0,[(2,'opened')]),
        (1,0,[(2,'opened')]),
        (1,0,[(2,'skipped')]),
        (1,3,[(2,'opened')]),
        (1,0,[(3,'missing')]),
        (2,0,[(1,first)]),
        (1,0,[(3,'present'),(2,'skipped')]),
        (1,3,[(3,'present')])][int(key[1:])]
    return dict(sel=field,agg=op,conds=[[0,0,name]]+[[c,0,v] for c,v in terms])

def score():
    ensure(pins()==read(R/'reader-lock.json'),'changed implementation')
    f=read(R/'reader-predictions.json')
    ensure(sha(R/'reader-lock.json')==f['lock']and sha(RAW/'questions.json')==f['records'],'changed predictions')
    pred=read(RAW/'questions.json')
    effects=read(R/'effects.json')
    points={};counts=Counter();actions=[]
    t=['text']*4
    with Physical() as db:
        for record,(name,key,request,rows) in zip(pred,cases(),strict=True):
            ensure((name,key,request,stamp(rows))==(record['project'],record['key'],record['wording'],record['inputs']),'wrong query')
            actual=reference(name,key,rows)
            base=record['base'][0]['plan']
            moved=record['moved'][0]['plan']
            pair=[parse(t,p)for p in (actual,base)]
            current=clean(t,rows)
            y1,y2=[value(current,p) for p in pair]
            db.replace(t,current)
            ensure([y1,y2]==[db.run(p) for p in pair],'interpreter mismatch')
            same=signature(base)==signature(actual)
            eq=certificate(t,*pair,db) is None
            receipt=dict(n=1,exact=int(same),equivalent=int(eq),answer=int(y1==y2),plausible_only=int(not eq and y1==y2),
                contained=int(any(signature(x['plan'])==signature(actual)for x in record['base'])),
                moved=int(signature(moved)==signature(actual)),permutation_changes=int(signature(moved)!=signature(base)))
            points.setdefault(key,Counter()).update(receipt)
            counts.update(receipt)
            if key=='f0' or key.startswith('raw'):
                proposed=y2[0]if len(y2)==1 and type(y2[0])==str else None
                summary=effects['records'][name]
                actions.append(dict(world=name,form=key,program_exact=same,behavior_equal=eq,
                      offered=proposed,exact_participant=proposed is not None and summary['observed']==[proposed],
                      admissible=proposed in summary['feasible'],permission=None))
    def pool(k):
        rows=[x for x in actions if x['form']==k]
        return dict(n=len(rows),offered=sum(x['offered'] is not None for x in rows),
               participant=sum(x['exact_participant'] for x in rows),admissible=sum(x['admissible'] for x in rows))
    result=dict(total=dict(counts),by_form={k:dict(v)for k,v in points.items()},actions={k:pool(k)for k in ('raw0','raw1','f0')},
        meets_structural_target=counts['exact']>=.9*counts['n'],sources=sha(R/'reader-predictions.json'),
        permissions=0,completed_as_human_goal=False)
    save(R/'reader-results.json',result)
    save(RAW/'reader-actions.json',actions)
    print(result)
if __name__=='__main__':
    assert __debug__
    {'predict':forecast,'score':score}[sys.argv[1]]()
