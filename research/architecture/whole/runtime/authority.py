"""Independent facts, advisory views and a single-use receipt for recording sandbox reviews."""
from bindings import *
import secrets,time,threading

def packet(v):
    goal='one text marker, unchanged remaining bytes and other pages'
    return dict(case=v['case'],parent=v['parent'],project=v['project'],revision=v['revision'],observation=v['cutoff'],
              generation=v['generation'],actor='research preview',goal=goal,roster=ROUTES,scope=v['scope'],
              proposal=v['submitted'],reader=v['reader_version'],direction=BASE['brief'],duration=BASE['scope'])

def mark(v):return stamp(packet(v))
def support(conditions):
    if set(conditions)!=set(HARD):raise Missing('incomplete contract')
    return {k:{'supported':True,'contradicted':False,'disputed':None,'unknown':None}.get(conditions[k])for k in HARD}

class Surface:
    """One graph used for a claim, hypothetical branches and a temporary eligibility test."""
    def __init__(self,current,measured,checks,mode='active',view=None):
        nodes=[];initial={};ids={}
        def add(k,p,fields=(),param=None):
            index=len(nodes);ids[k]=index
            nodes.append(Node(p,tuple(ids[x]for x in fields),param))
        def leaf(k,value,source='observed'):
            add(k,'source',param=source);initial[ids[k]]=value
        leaf('current',current)
        leaf('measured',measured)
        add('aligned','eq',('current','measured'))
        leaf('fresh',True)
        leaf('remaining',1)
        add('budget','ge',('remaining',),1)
        leaf('registered',True)
        for k in HARD:leaf(k,checks.get(k,None))
        body=('aligned','registered','fresh','budget',*HARD)
        add('valid','all',body)
        add('eligible','gate',('valid',))
        # A partner can prefer another solution. Advice, direction and estimates are separate from receipts.
        leaf('direction',BASE['brief'],'intent')
        leaf('recommendation',BASE['recommendation'],'preference')
        leaf('departure',True,'intent')
        add('chosen','select',('departure','direction','recommendation'))
        leaf('predicted',view,'model')
        leaf('concern',None,'assumption')
        add('proposal','tuple',('chosen','predicted','concern'))
        add('disagreement','eq',('chosen','recommendation'))
        add('case','tuple',('valid','proposal','disagreement'))
        self.ids=ids
        self.world=World(nodes,initial,mode,branch=stamp(['sandbox eligibility',current,measured]))
    def clone(self):
        obj=object.__new__(type(self))
        obj.ids=self.ids.copy()
        obj.world=self.world.fork()
        return obj
    def read(self,k):return self.world.values[self.ids[k]]
    def propose(self,changes,reason):
        items=sorted((self.ids[k],v)for k,v in changes.items())
        t=self.world.propose(items,reason)
        # Reproducible event keys are local to the graph. Capabilities are independent and ephemeral.
        return t._replace(event=stamp([t.branch,t.revision,t.writes,t.reason,t.base]))
    def advance(self,**changes):
        return self.world.commit(self.propose(changes,'replace input evidence'))
    def permit(self):return self.world.ticket(self.ids['eligible'])
    def full(self):return {k:self.read(k) for k in self.ids}
    def dependencies(self):
        keys=set(self.world.trace(self.ids['eligible']))
        return [k for k,i in self.ids.items() if i in keys]

def audited(ledger,head,claim,registry):
    refs=ledger.get(head,'whole/material')
    if claim!='whole/'+refs['case']:raise Missing('wrong case')
    def get(k):return ledger.bytes(refs[k])
    e=Evidence(refs['case'],get('trace'),get('effects'),get('queries'),get('prefix'),refs['origin'])
    result=e.resolve(registry)
    if ledger.get(head,'whole/current')!=packet(result):raise Missing('plan no longer current')
    if ledger.get(head,'whole/snapshot')!=result['inputs']:raise Missing('different observations')
    return result

class Reviews:
    """Process-local. The only possible operation records a review in a supplied private ledger."""
    def __init__(self,registry):
        self.registry=dict(registry)
        self.live={}
        self.lock=threading.RLock()
    def prepare(self,surface,ledger,head,task,limit=60.):
        with self.lock:
            if head!=ledger.head() or not 0<limit<=60.:raise Conflict('not the current review')
            if surface.read('current')!=task:raise Conflict('wrong task')
            ticket=surface.permit()
            token=secrets.token_urlsafe(24)
            self.live[token]=(surface,ticket,ledger,head,task,time.monotonic()+limit)
            return token
    def cancel(self,token):
        with self.lock:return self.live.pop(token,None) is not None
    def record(self,token,surface,ledger,head,task,claim):
        with self.lock:
            item=self.live.pop(token,None)
            if item is None:raise Conflict('missing, spent or restarted')
            original,ticket,owner,cut,expected,end=item
            with surface.world.lock:
                if original is not surface or expected!=task or owner is not ledger or head!=cut or ledger.head()!=cut:
                    raise Conflict('changed context')
                if time.monotonic()>=end or not surface.world.current(ticket):raise Conflict('no longer current')
                if surface.read('current')!=task or surface.read('measured')!=task:raise Conflict('different claim')
                # The engine is only asked to record a verdict about a past intervention.
                # Before committing it, recheck the complete bundle against the original independent pins.
                fresh=audited(ledger,head,claim,self.registry)
                verdict=mark(fresh)
                report=ledger.inspect(head,claim)
                if (verdict!=task or not all(v is True for v in fresh['attempted'].values())
                    or set(report['conditions'])!=set(HARD) or report['claim']['scope']['revision']!=task or report['branch']!='main'
                    or not report['eligible'] or any(status!='supported'for status in report['conditions'].values())):
                    raise Conflict('different or unsupported observation')
                if not surface.world.current(ticket) or time.monotonic()>=end:raise Conflict('review expired')
                return ledger.commit(head,'sandbox review only',{'whole/review':dict(claim=claim,task=task,
                             evidence=head,verdict='observed marker exercise passed',permission=None)})
