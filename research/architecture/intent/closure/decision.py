"""One advisory event stream on the pinned memory. Only disposable previews can change."""
import json,sys,secrets,time
from pathlib import Path
from copy import deepcopy
D=Path(__file__).resolve().parent
I=D.parent
M=I.parent/'memory'
sys.path.insert(0,str(M))
from connected import read,Checkpoints,copy_store
from store import encode,digest,Conflict

def load(path):return json.loads(path.read_text(encoding='utf8'))
def fingerprint(value):return digest(encode(value))

def initial(h):
    return dict(schema=1,project=h['project'],revision=h['snapshot'],version=0,
        subject=h['goal'],people=['requester','site visitors'],hard=[h['supplied_save_goal'],h['goal']],
        interpretations=h['pending']['alternatives'],questions=[h['pending']['next']],
        preference=dict(brief=h['brief'],scope=h['scope'],brand=h['brand']),
        advice=dict(choice=h['recommendation'],reason='inherited Chapter 3 recommendation'),
        chosen=None,signals={},outcomes=[],observations=[dict(source=h['snapshot'],preview=h['preview'],save=h['save'])],
        permission=None,source=h['snapshot'],origin='pinned memory',phase='base',
        project_pending=h['pending'],project_scope=h['scope'],project_brief=h['brief'])

class Journal:
    def __init__(self,path):
        self.path=path
        self.db=Checkpoints(path)
        self.pin=load(M/'handoff.json')
        assert read(self.db,self.pin['snapshot'])==self.pin
        self.times=[]
        self.history=[]
        self.grants={}
        self.current=self.db.head()
        if self.current==self.pin['snapshot']:
            self.state=initial(self.pin)
        else:
            self.state=self.db.get(self.current,'intent4/state')
        self.original=initial(self.pin)
    def record(self,expected,phase,origin,source,**changes):
        start=time.perf_counter_ns()
        if expected!=self.current or not origin or not source:raise Conflict('missing source or stale input')
        if self.current!=self.pin['snapshot'] and self.state!=self.db.get(self.current,'intent4/state'):
            raise Conflict('state differs from stored version')
        rules={
            'proposal':('reader',{'interpretations','questions','details'}),
            'pressure':('simulated operator',{'details'}),
            'brief':('simulated operator',{'case','options','preference','observations','chosen','advice','questions','interpretations','conditions'}),
            'operator choice':('simulated operator',{'chosen'}),
            'preview':('local readback',{'outcomes'}),
            'counterevidence':('local inspection',{'options','observations','advice'}),
            'brief change':('simulated operator',{'preference','chosen','advice'}),
            'probe':('controlled experiment',{'signals','details'}),
            'gate':('local audit',{'details'})}
        if phase not in rules or rules[phase][0]!=origin or set(changes)-rules[phase][1]:
            raise Conflict('wrong source role')
        if phase=='operator choice':
            if self.state['phase'] not in ('brief','pressure') or source!=self.state['case'] or changes.get('chosen') not in self.state['options']:
                raise Conflict('choice outside active case')
        if phase=='brief' and (changes.get('chosen') is not None or changes.get('case')!=source):
            raise Conflict('invalid scope')
        if phase=='brief change' and changes.get('chosen','missing') is not None:
            raise Conflict('stale choice')
        if set(changes)-{'subject','people','hard','interpretations','questions','preference','advice',
                         'chosen','signals','outcomes','observations','case','conditions','options','details'}:
            raise Conflict('restricted field')
        s=deepcopy(self.state)
        for k in ('observations','outcomes','hard'):
            if k in changes and changes[k][:len(s[k])]!=s[k]:raise Conflict('lost evidence or obligation')
        s.update(deepcopy(changes))
        s.update(version=s['version']+1,source=source,phase=phase,origin=origin)
        parent=self.current
        h=self.db.commit(parent,phase,{'intent4/state':s,'intent4/previous':parent})
        self.current=h
        self.grants.clear()
        self.state=s
        self.history.append(h)
        self.times.append((time.perf_counter_ns()-start)/1e6)
        return h
    def add(self,*args,**kw):return self.record(self.current,*args,**kw)
    def restart(self):
        self.grants.clear()
        self.db.close()
        self.db=Checkpoints(self.path)
        assert self.db.head()==self.current
        restored=self.db.get(self.current,'intent4/state')
        assert restored==self.state
        self.state=restored
    def rollback_probe(self):
        start=self.current
        self.db.fork('discarded',start)
        imagined=self.db.commit(start,'imagined proposal',{'intent4/branch-only':True},branch='discarded')
        assert self.db.head()==start and self.db.head('discarded')==imagined
        assert 'intent4/branch-only' not in self.db.load(start)
        try:self.record(imagined,'pressure','test','wrong branch')
        except Conflict:pass
        else:raise AssertionError('cross branch write')
    def authorize_preview(self,choice,root):
        # Called by the synthetic operator only. Fresh process-local capabilities.
        s=self.state
        if s['phase']!='operator choice' or s['chosen']!=choice or s['questions'] or choice not in s['options']:
            raise Conflict('no settled choice')
        if not s['options'][choice]['valid']:raise Conflict('invalid alternative')
        token=secrets.token_hex(16)
        self.grants[token]=(self.current,choice,root.resolve(),s['options'][choice]['hash'])
        return token
    def preview(self,token,choice,root,raw):
        grant=self.grants.pop(token,None)
        if grant is None or grant!=(self.current,choice,root.resolve(),digest(raw)):
            raise Conflict('invalid or stale capability')
        if self.db.head()!=self.current or self.db.get(self.current,'intent4/state')!=self.state:
            raise Conflict('changed state')
        # Exclusive creation in the caller's temporary directory. No user paths or code execution.
        target=root/'preview'
        with target.open('xb') as file:file.write(raw)
        output=target.read_bytes()
        if output!=raw:raise Conflict('preview changed')
        self.add('preview','local readback',digest(output),outcomes=self.state['outcomes']+[
            dict(case=self.state['case'],scope=self.state['preference']['scope'],choice=choice,artifact=digest(output))])
        return output

def reject(call):
    try:call()
    except Conflict:return
    raise AssertionError('invalid transition accepted')
