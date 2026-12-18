"""Exercise a real Trac wiki history and read its SQLite source independently."""
import sqlite3,sys,hashlib,random,tempfile
from pathlib import Path
from datetime import datetime,timezone
from binding import bind,signatures
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'tracvendor'))
from trac.env import Environment
from trac.wiki.model import WikiPage

CARD=dict(file='DeveloperGuide',body='Run the unit tests before packaging.',reference='Explain packaging',
          person='orion',instant='1691213098')
CAL=dict(file='TeamHandbook',body='Check the spelling.',reference='Review notes',
         person='cassiopeia',instant='1672950105')
SUB=dict(file='ReleasePlan',body='Update the version string.',reference='Prepare release',
         person='vega',instant='1660207391')


def create(root,seed):
    env=Environment(str(root),create=True,default_data=False)
    rng=random.Random(seed)
    keys=sorted(CARD)
    rng.shuffle(keys)
    calibration=[{k:(SUB if b else CAL)[k] for k,b in zip(keys,row,strict=True)}
                 for row in signatures(len(keys),seed)]
    trials=[CARD]+[dict(CARD,**{k:SUB[k]}) for k in ('person','instant','file','body','reference')]
    trials.extend([CARD,dict(CARD,person=SUB['person'],instant=SUB['instant'])])
    rows=calibration+trials
    order=list(range(len(rows)))
    rng.shuffle(order)
    targets={}
    try:
        for i in order:
            c=rows[i]
            p=WikiPage(env,c['file'])
            if p.text==c['body']:
                p.text='Intermediate working draft.'
                p.save('editor','Temporary working draft',t=datetime.fromtimestamp(1691200000+i,timezone.utc))
            p.text=c['body']
            p.save(c['person'],c['reference'],t=datetime.fromtimestamp(int(c['instant']),timezone.utc))
            targets[i]=(p.name,p.version)
    finally:
        env.shutdown()
    # Read a fresh environment. No values are sourced from the write arguments.
    env=Environment(str(root))
    try:
        data={}
        for i,(name,version) in targets.items():
            p=WikiPage(env,name,version)
            v=dict(page=p.name,revision=str(p.version),owner=p.author,body=p.text,summary=p.comment,
                   stamp=str(int(p.time.timestamp())),readonly=str(p.readonly))
            data[i]={hashlib.sha256(f'{seed}::{k}'.encode()).hexdigest()[:14]:x for k,x in v.items()}
    finally:
        env.shutdown()
    samples=[(a,data[i]) for i,a in enumerate(calibration)]
    mapping=bind(samples)
    if len(mapping)!=len(CARD):
        raise ValueError('incomplete mapping')
    selected=[(f'w{order.index(i)}',targets[i],data[i]) for i in range(len(calibration),len(rows))]
    indexes=[[0],[1],[2],[3],[4],[5],[0,6],[7],[1,2],[0,1],[0,2],[0,7],[1,7],[2,7],[0,1,2,7]]
    windows=[{selected[i][0]:selected[i][2] for i in subset} for subset in indexes]
    return samples,mapping,windows,{k:ref for k,ref,_ in selected}


def independent(root,refs):
    db=sqlite3.connect((root/'db/trac.db').as_uri()+'?mode=ro',uri=True)
    records={}
    try:
        for name,(page,v) in refs.items():
            row,=db.execute('SELECT name, text, author, comment, time FROM wiki WHERE name=? AND version=?',(page,v))
            records[name]=dict(file=row[0],body=row[1],person=row[2],reference=row[3],instant=str(row[4]//1000000))
    finally:
        db.close()
    return records


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'trac'
        samples,mapping,windows,refs=create(root,43628)
        actual=independent(root,refs)
        assert len(windows)==15
        for rows in windows:
            for k,row in rows.items():
                assert {r:row[c] for r,c in mapping.items()}==actual[k]
        print('Trac native roundtrip',len(actual))
