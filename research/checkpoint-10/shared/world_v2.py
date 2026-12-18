"""Two local storage adapters. All documents and schedules are generated here."""
from pathlib import Path
import psutil,os
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import tempfile,sys,json,sqlite3,random,time,itertools,hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]/'lm1/pylib'))
from diskcache import Cache

class Sql:
    def __init__(self):
        self.db=sqlite3.connect(':memory:',isolation_level=None)
        self.db.execute('create table docs(id integer primary key, history text)')
    def put(self,k,value):
        self.db.execute('insert or replace into docs values (?,?)',(k,json.dumps(value)))
    def get(self,k):
        return json.loads(self.db.execute('select history from docs where id=?',(k,)).fetchone()[0])
    def close(self):self.db.close()
class Local:
    def __init__(self,path):self.db=Cache(path,eviction_policy='none')
    def put(self,k,value):
        assert self.db.set(k,json.dumps(value))
    def get(self,k):return json.loads(self.db.get(k))
    def close(self):self.db.close()
# The store holds a revision log. Each revision has a request key and a payload.
ACTIONS=['wait','resend','compare_revision','deduplicate']
FIELDS=['revision','current_author','payload_relation','previous_author','dispatch','connection','replica_author','queue_depth','replica_relation']
def run(store,number,params):
    phase,peers,same,replica,route,noise,later=params
    # Route reports are imperfect. Multiple physical states can yield the same observation.
    k=number*10;request='A';doc='draft-'+str(number)
    store.put(k,[['base','old']])
    def append(key,author,text):
        before=store.get(key)
        store.put(key,before+[[author,text]])
    if phase=='committed':append(k,request,doc)
    for i in range(peers):append(k,'B',doc if same else 'other-'+str(i))
    h=store.get(k);tip=h[-1];copy=h[max(0,len(h)-1-replica)]
    obs=[len(h)-1,tip[0],int(tip[1]==doc),h[-2][0] if len(h)>1 else '-',
         route,noise%2,copy[0],(noise+int(phase.startswith('late')))%3,int(copy[1]==doc)]
    branches=[]
    for i,action in enumerate(ACTIONS):
        b=k+1+i;store.put(b,h)
        if phase=='late_before':append(b,request,doc)
        if later=='before':append(b,'B','late-edit')
        at=store.get(b)
        if action=='resend' or (action=='compare_revision' and len(at)==1) or (action=='deduplicate' and at[-1][0]!=request):
            append(b,request,doc)
        if phase=='late_after':append(b,request,doc)
        if later=='after':append(b,'B','late-edit')
        final=store.get(b)
        assert final[:len(h)]==h and store.get(k)==h
        authors=[a for a,_ in final]
        writes=authors.count(request)
        lost=any('A' in authors[j+1:] for j,a in enumerate(authors) if a=='B')
        outcomes=[int(writes>0),int(final[-1][1]==doc),int(writes>1),int(lost),int(len(at)<len(final) and final[len(at)][0]=='A')]
        # Last feature is whether this action itself wrote, independent of later work.
        outcomes[-1]=int(action=='resend' or (action=='compare_revision' and len(at)==1) or (action=='deduplicate' and at[-1][0]!=request))
        branches.append([outcomes,final])
    return dict(id=number,context=params,visible='timeout',fields=obs,before=h,branches=branches)
def schedules(seed,n):
    rng=random.Random(seed)
    for _ in range(n):
        phase=rng.choices(['lost','committed','late_before','late_after'],[4,4,1,1])[0]
        peers=rng.choices([0,1,2],[5,3,2])[0]
        same=rng.random()<.3
        replica=rng.choice([0,1,2])
        route=int((phase!='lost')!=(rng.random()<.18))
        noise=rng.randrange(12)
        # Exact twins through the decision point, with different unobservable subsequent events.
        for later in ('none','before','after'):
            yield [phase,peers,same,replica,route,noise,later]
def collect(which):
    assert which in ['development','heldout']
    tick=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='forma-',dir=D) as tmp:
        store=Sql() if which=='development' else Local(tmp)
        try:
            with (D/('v2-'+which+'.jsonl')).open('w') as f:
                for i,p in enumerate(schedules(771 if which=='development' else 889,600 if which=='development' else 400)):
                    f.write(json.dumps(run(store,i,p))+'\n')
        finally:store.close()
    print(which,i+1,'episodes','seconds',round(time.perf_counter()-tick,3))
if __name__=='__main__':collect(sys.argv[1])
