"""Native Mercurial project, disposable and local. No remote, global configuration or hooks."""
import json, os, sys, tempfile, subprocess, random, hashlib
from pathlib import Path
from binding import signatures, bind

D = Path(__file__).resolve().parent
VENDOR = D / 'vendor'
sys.path.insert(0,str(VENDOR))
os.environ['HGRCPATH'] = ''
os.environ['HGPLAIN'] = '1'
from mercurial import hg, ui

BASE = dict(file='count.py',body='return len(series)',reference='record size',
            person='river@example.invalid',instant='1691211001')
OTHER = dict(file='mean.py',body='return sum(series)',reference='record total',
             person='remy@example.invalid',instant='1691211203')
TRAIN = dict(file='trace.py',body='return status',reference='record status',
             person='oscar@example.invalid',instant='1683020300')


def run(root,*args):
    env = dict(os.environ,PYTHONPATH=str(VENDOR),HGRCPATH='',HGPLAIN='1',HGENCODING='utf-8')
    return subprocess.check_output([sys.executable,'-B','-c','from mercurial import dispatch;dispatch.run()',*args],
                                   cwd=root,env=env)


def create(root,seed):
    rng = random.Random(seed)
    keys = sorted(BASE)
    rng.shuffle(keys)
    calibration=[{k:(OTHER if bit else TRAIN)[k] for k,bit in zip(keys,bits,strict=True)}
                 for bits in signatures(len(keys),seed)]
    # Only the harness knows which record has a given perturbation.
    trials=[dict(BASE)]+[dict(BASE, **{k:OTHER[k]}) for k in ('person','instant','file','body','reference')]
    trials.extend([dict(BASE),dict(BASE,person=OTHER['person'],instant=OTHER['instant'])])
    cards=calibration+trials
    order=list(range(len(cards)))
    rng.shuffle(order)
    root.mkdir()
    run(root,'init')
    index={}
    for rev,i in enumerate(order):
        card=cards[i]
        # Independent modules avoid identical-content suppression on repeated saves.
        path=root/('component%02d'%rev)/card['file']
        path.parent.mkdir()
        path.write_bytes((card['body']+'\n').encode())
        run(root,'commit','-A','-q','-u',card['person'],'-d',card['instant']+' 0','-m',card['reference'])
        index[i]=rev
    run(root,'verify','-q')
    return calibration,[index[i] for i in range(len(cards))]


def read(root,seed):
    # The API view uses opaque field names and additional nuisance fields.
    repo=hg.repository(ui.ui(),os.fsencode(root))
    result={}
    try:
        for i in range(len(repo)):
            ctx=repo[i]
            name,=ctx.files()
            fields=dict(owner=ctx.user().decode(),when=str(int(ctx.date()[0])),
                        summary=ctx.description().decode(),branch=ctx.branch().decode(),
                        base=name.decode().split('/',1)[1],data=ctx[name].data().decode().rstrip('\n'),
                        node=ctx.hex().decode(),module=name.decode().split('/')[0])
            result[i]={hashlib.sha256(f'{seed}-{k}'.encode()).hexdigest()[:16]:v for k,v in fields.items()}
    finally:
        repo.close()
    return result


def independent(root):
    # Direct native text exports. No observer, field mapping or calibration answers.
    records={}
    for row in json.loads(run(root,'log','-v','-T','json')):
        path,=row['files']
        data=run(root,'cat','-r',row['node'],path)
        records[row['rev']]=dict(file=Path(path).name,body=data.decode().removesuffix('\n'),
                                  reference=row['desc'],person=row['user'],instant=str(row['date'][0]))
    return records


GROUPS=[[0],[1],[2],[3],[4],[5],[0,6],[7],[1,2],[0,1],[0,2],[0,7],[1,7],[2,7],[0,1,2,7]]


def observation(root,seed):
    cal,idx=create(root,seed)
    data=read(root,seed)
    samples=[(a,data[j]) for a,j in zip(cal,idx[:len(cal)],strict=True)]
    mapping=bind(samples)
    if len(mapping)!=len(BASE):
        raise ValueError("unidentifiable calibration")
    ids=idx[len(cal):]
    windows=[{str(ids[k]):data[ids[k]] for k in group} for group in GROUPS]
    return samples,mapping,windows


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'source'
        samples,mapping,windows=observation(root,6342)
        actual=independent(root)
        for group in windows:
            for k,obs in group.items():
                assert {f:obs[col] for f,col in mapping.items()}==actual[int(k)]
        print(len(samples),len(mapping),len(windows),len(actual))
