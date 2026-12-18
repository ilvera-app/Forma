"""Join a real trace, a proposed program and independent interventions using original bytes."""
from ancestry import *
import math,collections
from html.parser import HTMLParser
from dataclasses import dataclass
sys.path.insert(0,str(R.parent/'program'))
from witness import parse,clean,value,Unsupported
ACT=RAW/'actions'
BASE=read(M/'handoff.json')
HEAD=read(R/'resume.json')['past']
ROUTES=BASE['routes']
HARD=('single','participant','only_permitted_file','status','body_preserved','one_text_node','others_preserved')
SCOPE='managed preview, supplied route roster, document text'
def manifest():
    files=('protocol.md','scenarios.md','lineage.json','resume.json','observer.json','proposals.json','effects.json',
           'questions.md','reader-lock.json','reader-predictions.json','reader-results.json','../program/portable.json',
           '../program/witness.py','../ci/results.json','../taste/results.json')
    return {f:sha(R/f)for f in files}
def load_manifest():
    p=read(R/'bound-sources.json')
    ensure(p==manifest(),'changed upstream decision')
    ensure(sha(R/'proposals.json')==read(R/'effects.json')['proposals'],'effects not bound to this roster')
    ensure(read(R/'reader-predictions.json')['records']==sha(RAW/'questions.json'),'changed reader')
    return stamp(p)
def load_checked(path,ref):
    b=path.read_bytes()
    ensure(digest(b)==ref,'different observation '+path.name)
    return json.loads(b)

def read_files(record):
    state=record['state']
    seen=record['trace']
    ensure(not seen['unsupported']and not record['permission'],'invalid trace')
    ensure(record['source']==HEAD and record['route']=='I' and seen['path']==ROUTES['I'],'cross-world trace')
    result=[]
    for path in state['catalog']:
        if path not in state['inputs']:continue
        obs=seen['reads'].get('file|'+path)
        if obs is None:continue
        ensure(state['inputs'][path]==obs,'newer source needed')
        result.append(path)
    return result

def rows_of(name,record):
    chosen=set(read_files(record))
    return [[name,path,'opened' if path in chosen else 'skipped',
             'present' if path in record['state']['inputs'] else 'missing']for path in record['state']['catalog']]
def answer(rows,record):
    ensure(stamp(rows)==record['inputs'],'query used a different table')
    types=['text']*4
    result=[]
    for guess in record['base']:
        try:
            operand=parse(types,guess['plan'])
            response=list(value(clean(types,rows),operand))
        except Unsupported:response=None
        result.append(dict(answer=response,confidence=guess['p'],program=guess['plan']))
    return result
def proposed(guesses):
    top=guesses[0]['answer']
    return top[0]if top and len(top)==1 and type(top[0])==str else None

def obtain_pages(obj):
    ensure(set(obj)==set(ROUTES),'missing or additional route')
    result={}
    for key,v in obj.items():
        ensure(v['path']==ROUTES[key] and type(v['status'])is int,'identity')
        data=bytes.fromhex(v['body'])
        ensure(digest(data)==v['fingerprint'],'page content changed')
        result[key]=(v['status'],data)
    return result

class Document(HTMLParser):
    def __init__(self,target,data):
        super().__init__()
        self.target=target
        self.count=0;self.blocked=0
        self.suppressed={'style','head','title','script','template','noscript'}
        self.feed(data.decode('utf-8'));self.close()
    def handle_data(self,value):
        if not self.blocked:self.count+=value.count(self.target)
    def handle_starttag(self,k,attrs):
        if k in self.suppressed:self.blocked+=1
    def handle_endtag(self,k):
        if k in self.suppressed:self.blocked=max(0,self.blocked-1)

def predict_writes(record,candidate,observed):
    # A proposal may be produced without a trace or with several active names.
    # This function states only the intended tests. Facts come from assess_write.
    return dict(candidate=candidate,anchor=record['state']['revision'],matched=candidate in observed,
                operation='append a marker to one text leaf',assumptions=['exclusive read','marker emitted','no other page changes'],
                permission=None)

def assess_write(record,measurements,path):
    current=record['state']
    active=read_files(record)
    unique=active[0]if len(active)==1 else None
    facts=dict.fromkeys(HARD)
    facts['single']=unique is not None
    facts['participant']=unique==path and path is not None
    if path is None or path not in measurements['each']:return facts
    old=obtain_pages(measurements['baseline'])
    new=obtain_pages(measurements['each'][path])
    earlier=current['inputs']
    updated=measurements['work'][path]['inputs']
    delta=[k for k in sorted(earlier.keys()|updated.keys()) if earlier.get(k)!=updated.get(k)]
    token=record['token']
    literal=token.encode()
    ensure(all(literal not in pair[1]for pair in old.values()),'prior marker')
    before=old['I'][1];after=new['I'][1]
    facts['only_permitted_file']=bool(delta==[path] and path in current['catalog'] and path in earlier)
    facts['status']=old['I'][0]==200==new['I'][0]
    facts['body_preserved']=after.count(literal)==1 and before==after.replace(literal,b'')
    facts['one_text_node']=Document(token,after).count==1
    facts['others_preserved']=all(old[k]==new[k] for k in ROUTES if k!='I')
    return facts

@dataclass(frozen=True)
class Evidence:
    name:str
    trace:bytes
    effects:bytes
    queries:bytes
    prefix:bytes
    origin:str
    def identity(self):
        return stamp([self.name,digest(self.trace),digest(self.effects),digest(self.queries),digest(self.prefix),self.origin])
    def blobs(self):return (self.trace,self.effects,self.queries,self.prefix)
    def resolve(self,trust):
        ensure(self.name in trust and trust[self.name]==self.identity(),'unregistered artifact bundle')
        record=json.loads(self.trace);effects=json.loads(self.effects)
        ensure(effects['proposal']==digest(self.trace),'the measurement covers different proposals')
        ensure(record['records']==stamp([self.name,record['state'],record['trace'],record['choices'],record['token']]),'wrong trace')
        subset=record['state']['catalog']
        paths=[k for k in subset if k in record['state']['inputs']]
        ensure(set(effects['each'])==set(effects['work'])==set(paths),'incomplete intervention coverage')
        pages=obtain_pages(effects['baseline'])
        trace=record['trace']
        ensure((trace['status'],bytes.fromhex(trace['body']))==pages['I'] and digest(pages['I'][1])==trace['fingerprint'],'observer disagreement')
        if self.name=='inherited':
            ensure(trace['fingerprint']==BASE['preview']['claim']['identity']['digest'],'original preview changed')
            ensure(stamp(record['state']['inputs'])==BASE['source_index'],'original inputs changed')
        active=read_files(record)
        history=json.loads(self.prefix)
        ensure(history[-len(subset):]==rows_of(self.name,record),'stale read table')
        incoming=json.loads(self.queries)
        ensure(all(q['project']==self.name and q['version']==sha(R.parent/'program/portable.json')for q in incoming),'wrong model')
        responses={q['key']:answer(history,q) for q in incoming}
        candidate=proposed(responses['f0'])
        # Preserve both original raw questions. The structured control is separately labeled.
        original={k:proposed(v) for k,v in responses.items() if k.startswith('raw')}
        checks=assess_write(record,effects,candidate)
        proposals=[predict_writes(record,k,active)for k in subset]
        for k in paths:obtain_pages(effects['each'][k])
        details={k:assess_write(record,effects,k)for k in paths}
        return dict(case=self.name,project=BASE['project'],parent=HEAD,scope=SCOPE,
               revision=record['state']['revision'],generation=record['state']['generation'],
               available=paths,observed=active,proposals=proposals,submitted=candidate,
               control_question=next(q['wording']for q in incoming if q['key']=='f0'),
               unassisted=original,predictions=responses['f0'],reader_version=incoming[0]['version'],
               attempted=checks,alternatives=details,inputs=self.identity(),
               cutoff=stamp([self.name,digest(self.trace),digest(self.queries),digest(self.prefix)]),permission=None)

def artifacts():
    token=load_manifest()
    directory=read(R/'proposals.json')['files']
    real=read(R/'effects.json')['records']
    entries=collections.defaultdict(list)
    for proposal in read(RAW/'questions.json'):
        if proposal['key']in ('raw0','raw1','f0'):entries[proposal['project']].append(proposal)
    ensure(set(directory)==set(entries)==set(real),'inconsistent populations')
    evidence=[];prefix=[]
    for k,h in directory.items():
        path=ACT/(k+'.json')
        row=load_checked(path,h)
        prefix+=rows_of(k,row)
        original=path.read_bytes()
        reply=(ACT/(k+'-real.json')).read_bytes()
        ensure(digest(reply)==real[k]['record'] and digest(original)==h,'changed responses')
        evidence.append(Evidence(k,original,reply,encode(entries[k]),encode(prefix),token))
    trust={a.name:a.identity()for a in evidence}
    return tuple(evidence),trust

if __name__=='__main__':
    check_lineage()
    save(R/'bound-sources.json',manifest())
    pack,trust=artifacts()
    decision=read(R/'effects.json')['records']
    n=0
    for b in pack:
        v=b.resolve(trust)
        ok=all(z is True for z in v['attempted'].values())
        expected=decision[b.name]
        ensure(v['observed']==expected['observed'] and ok==bool(expected['feasible']),'inconsistent verdict')
        for k,fields in v['alternatives'].items():
            ensure(all(q is True for q in fields.values())==expected['verdicts'][k]['eligible'],'changed alternative')
        n+=int(ok)
    print('agreement',len(pack),n,flush=True)
