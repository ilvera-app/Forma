"""Independent uninstrumented observations of every proposed intervention. No work outside copies."""
from observe_world import *
from collections import Counter

class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden=[];self.words=[]
    def handle_starttag(self,k,attrs):
        if k in ('script','style','head','title','template','noscript'):self.hidden.append(k)
    def handle_endtag(self,k):
        if self.hidden and k==self.hidden[-1]:self.hidden.pop()
    def handle_data(self,data):
        if not self.hidden:self.words.append(data)

def body(record):
    html=bytes.fromhex(record['body'])
    ensure(digest(html)==record['fingerprint'],'foreign response')
    return html
def occurrences(record,token):
    doc=Text()
    doc.feed(body(record).decode('utf8'))
    doc.close()
    return sum(s.count(token)for s in doc.words)
def same(a,b):
    return a['status']==b['status'] and a['path']==b['path'] and body(a)==body(b)
def compare(record,trial,filename):
    initial=trial['baseline']
    modified=trial['each'][filename]
    before,after=initial['I'],modified['I']
    old=record['state']['inputs']
    updated=trial['work'][filename]['inputs']
    touched=[k for k in sorted(old.keys()|updated.keys()) if old.get(k)!=updated.get(k)]
    token=record['token']
    literal=token.encode()
    ensure(all(not literal in body(v)for v in initial.values()),'prior token')
    switches=[k for k in sorted(ROUTES)if not same(initial[k],modified[k])]
    text=occurrences(after,token)
    raw=body(after).count(literal)
    permitted=record['choices']['reads']==[filename]
    eligible=(permitted and before['status']==200 and after['status']==200 and touched==[filename]
              and raw==text==1 and body(after).replace(literal,b'')==body(before) and switches==['I'])
    return dict(exclusive=permitted,touched=touched,affected=switches,raw=raw,text=text,eligible=eligible)

def experiment(name,edits,work,pin_hash):
    proposal=SOURCES/(name+'.json')
    ensure(sha(proposal)==pin_hash,'unbound prediction')
    plan=read(proposal)
    t=ticks()
    measured=[]
    def snap(change=None):
        file=work/'application.sqlite'
        if file.exists():file.unlink()
        duplicate(M/'consequences/app.sqlite',file)
        with contextlib.closing(sqlite3.connect(file)) as db:
            state=prepare(db,file,edits)
            ensure(state==plan['state'],'stale participant scope')
            if change is not None:
                ensure(change in state['catalog'],'unsupported write')
                old=driver.resources(db)[change]
                ensure(re.fullmatch(rb'[A-Za-z0-9 ]+',old),'plain template required')
                driver.change(db,[(change,old+plan['token'].encode())])
                state=materials(db)
            pages={}
            for key in ROUTES:
                obs,ms=observe(db,key,False)
                measured.append(ms)
                ensure(not obs['reads'] and not obs['unsupported'],'unexplained observer activity')
                pages[key]=obs
            ensure(state==materials(db),'render changed inputs')
            return pages,state
    base,_=snap()
    ensure(same(base['I'],plan['trace']),'capture disagreement')
    evidence=dict(baseline=base,work={},each={},proposal=pin_hash)
    valid=plan['choices']['available']
    ensure(valid==[k for k in plan['state']['catalog']if k in plan['state']['inputs']],'candidate removed')
    for item in valid:
        out,state=snap(item)
        evidence['each'][item]=out;evidence['work'][item]=state
    results={item:compare(plan,evidence,item)for item in valid}
    path=SOURCES/(name+'-real.json')
    save(path,evidence)
    winners=[k for k,v in results.items()if v['eligible']]
    ensure(len(winners)<=1,'ambiguous edit')
    summary=dict(observed=plan['choices']['reads'],verdicts=results,feasible=winners,record=sha(path))
    cost=dict(renders=len(measured),ms=measured,with_setup_ms=elapsed(t))
    return summary,cost

def analyze(records):
    status=Counter()
    methods={}
    for name,row in records.items():
        plan=read(SOURCES/(name+'.json'))
        valid=plan['choices']['available']
        observed=row['observed']
        seen=[r for k,r in row['verdicts'].items()if k in observed]
        status['worlds']+=1
        status['feasible']+=int(bool(row['feasible']))
        status['possible']+=len(valid)
        status['unique']+=int(len(observed)==1)
        status['multiple']+=int(len(observed)>1)
        status['absent']+=int(not observed)
        status['no_bytes']+=int(any('I'not in x['affected']for x in seen))
        status['comment_or_hidden']+=int(any(x['raw'] and x['text']==0 for x in seen))
        status['shared']+=int(any(any(k!='I'for k in x['affected'])for x in seen))
        status['untraced_index_change']+=sum('I'in x['affected'] and k not in observed for k,x in row['verdicts'].items())
        for key,z in plan['choices']['proposed'].items():
            stats=methods.setdefault(key,Counter())
            stats['attempted']+=int(z is not None)
            stats['accurate_file']+=int(z is not None and observed==[z])
            stats['admissible']+=int(z in row['feasible'])
            stats['ineligible_attempts']+=int(z is not None and z not in row['feasible'])
            stats['withheld']+=int(z is None)
        m=methods.setdefault('random_expected',Counter())
        m['attempted']+=int(bool(valid))
        m['accurate_file']+=int(len(observed)==1)/max(1,len(valid))
        m['admissible']+=len(row['feasible'])/max(1,len(valid))
        m['ineligible_attempts']+=int(bool(valid))-len(row['feasible'])/max(1,len(valid))
        m['withheld']+=int(not valid)
    return dict(methods={k:dict(x)for k,x in methods.items()},population=dict(status))

def grade():
    ensure(read(R/'observer.json')==pin(),'changed code')
    inputs=read(R/'proposals.json')
    ensure(inputs['inputs']==sha(R/'observer.json') and set(inputs['files'])==set(CASES),'missing or changed predictions')
    results={};cost={}
    with local() as (work,_,ledger):
        for i,(name,edits) in enumerate(cases()):
            history=SOURCES/(name+'-done.json')
            if not history.exists():
                row,t=experiment(name,edits,work,inputs['files'][name])
                save(history,dict(summary=row,cost=t))
            x=read(history)
            row=x['summary']
            ensure(sha(SOURCES/(name+'-real.json'))==row['record'],'changed outcomes')
            ensure(sha(SOURCES/(name+'.json'))==inputs['files'][name],'changed proposal')
            results[name]=row;cost[name]=x['cost']
            if i==0:print('original experiment',row,flush=True)
            elif i%6==0:print('measured',i,flush=True)
    stats=analyze(results)
    save(R/'effects.json',dict(records=results,totals=stats,proposals=sha(R/'proposals.json')))
    save(R/'costs.json',cost)
    print(stats,flush=True)
if __name__=='__main__':grade()
