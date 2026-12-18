"""Disposable Trac issue project. The reader receives opaque columns and calibration traces."""
from datetime import datetime,timezone
from pathlib import Path
import tempfile,hashlib,random,sqlite3,sys
D=Path(__file__).resolve().parent
I=D.parent
sys.path.insert(0,str(I/'linked'))
sys.path.insert(0,str(I/'linked/tracvendor'))
from binding import bind,signatures
from trac.env import Environment
from trac.ticket.model import Ticket
from trac.util.datefmt import to_timestamp

CARD=dict(file='renderer',body='Show empty data without a spinner',reference='Empty view',
          person='nora',instant='1691211001')
X=dict(file='parser',body='Repair number parsing',reference='Decimal input',person='fin',instant='1672950105')
Y=dict(file='footer',body='Correct a typo',reference='Address text',person='lea',instant='1660207391')
WINDOWS=[[0],[1],[2],[3],[4],[5],[0,6],[7],[1,2],[0,1],[0,2],[0,7],[1,7],[2,7],[0,1,2,7]]

def project(root,seed):
    rng=random.Random(seed)
    keys=sorted(CARD)
    rng.shuffle(keys)
    calibration=[{k:(X if bit else Y)[k] for k,bit in zip(keys,bits,strict=True)} for bits in signatures(5,seed)]
    trials=[CARD]+[dict(CARD,**{k:X[k]}) for k in ('person','instant','file','body','reference')]
    trials.extend([CARD,dict(CARD,person=X['person'],instant=X['instant'])])
    dataset=calibration+trials
    indexes=rng.sample(range(len(dataset)),len(dataset))
    ids={}
    env=Environment(str(root),create=True,default_data=True)
    try:
        for i in indexes:
            row=dataset[i]
            ticket=Ticket(env)
            for k,attr in [('file','component'),('body','description'),('reference','summary'),('person','reporter')]:
                ticket[attr]=row[k]
            ids[i]=str(ticket.insert(when=datetime.fromtimestamp(int(row['instant']),timezone.utc)))
    finally:env.shutdown()
    # Read actual persisted values through a new connection.
    db=sqlite3.connect((root/'db/trac.db').as_uri()+'?mode=ro',uri=True)
    try:
        query=db.execute('SELECT id,description,reporter,component,summary,time/1000000,status,type FROM ticket')
        columns=[hashlib.sha256(f'{seed}-{c[0]}'.encode()).hexdigest()[:20] for c in query.description]
        records={str(r[0]):{k:str(v) for k,v in zip(columns,r,strict=True)} for r in query}
    finally:db.close()
    samples=[(c,records[ids[j]]) for j,c in enumerate(calibration)]
    mapping=bind(samples)
    if len(mapping)!=5:raise ValueError('missing or ambiguous mapping')
    for col in mapping.values():
        assert not bind([(v,{k:x for k,x in row.items() if k!=col}) for v,row in samples])
        assert not bind([(v,dict(row,duplicate=row[col])) for v,row in samples])
    names=[ids[j+len(samples)] for j in range(len(trials))]
    windows=[{names[j]:records[names[j]] for j in g} for g in WINDOWS]
    return mapping,windows

def actual(root,windows):
    env=Environment(str(root))
    try:
        rows={}
        for i in sorted({i for g in windows for i in g}):
            t=Ticket(env,int(i))
            rows[i]=dict(file=t['component'],body=t['description'],reference=t['summary'],
                         person=t['reporter'],instant=str(to_timestamp(t['time'])))
        return rows
    finally:env.shutdown()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'app'
        m,w=project(path,35722)
        other=actual(path,w)
        assert len(w)==15 and len(other)==8
        for g in w:
            for i,r in g.items():assert {k:r[v] for k,v in m.items()}==other[i]
        print('Native ticket storage matched both reads. No language trials.')
