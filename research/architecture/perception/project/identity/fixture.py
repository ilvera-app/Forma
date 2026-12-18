import sys,json,subprocess,tempfile,hashlib,shutil,html,re,random,time
from itertools import permutations
from collections import Counter,defaultdict
from pathlib import Path
from match import *
D=Path(__file__).resolve().parent
P=D.parent
src=P/'upstream/examples/tutorial'
assert __debug__ and hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'protocol.sha256').read_text().strip()
assert subprocess.check_output(['git','-C',P/'upstream','rev-parse','HEAD'],text=True).strip()=='2c1b30d0503cfb064f1cb252e6614a06915a362a'
def manifest():
    return {p.relative_to(src).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in src.rglob('*') if p.is_file()}
base=json.loads((P/'manifest.json').read_text())['base']
assert manifest()==base
tmp=tempfile.TemporaryDirectory()
root=Path(tmp.name)/'app'
shutil.copytree(src,root)
sys.path[:0]=[str(root),str(P.parent.parent/'foundation')]
from flaskr import create_app
from flaskr.db import init_db,get_db
from core import World,Node,Reject
app=create_app({'TESTING':True,'DATABASE':str(root/'identity.sqlite')})
writer=app.test_client()
public=app.test_client()
with writer.session_transaction() as sess:sess['user_id']=1
rng=random.Random(31212)

def reset(items):
    with app.app_context():
        init_db()
        db=get_db()
        db.execute("INSERT INTO user VALUES (1,'writer','-')")
        db.executemany("INSERT INTO post(author_id,title,body) VALUES(1,?,?)",items)
        db.commit()

def post(i,pair):
    r=writer.post(f'/{i}/update' if i else '/create',data=dict(zip(('title','body'),pair)))
    assert r.status_code==302

def view(canonical=False):
    def read(c):
        blocks=re.findall(r'<article.*?>(.*?)</article>',c.get('/').text,re.S)
        assert blocks and all('by writer on' in b for b in blocks)
        return [tuple(html.unescape(re.search(fr'<{t}[^>]*>(.*?)</{t}>',b,re.S)[1]) for t in ('h1','p')) for b in blocks],blocks
    shown,blocks=read(public)
    assert all('/update' not in x for x in blocks)
    check,owned=read(writer)
    assert shown==check
    ids=[int(re.search(r'href="/(\d+)/update"',b)[1]) for b in owned]
    with app.app_context():
        actual={i:(x,y) for i,x,y in get_db().execute('SELECT id,title,body FROM post')}
    assert dict(zip(ids,shown))==actual
    order=list(range(len(ids)))
    if canonical:order.sort(key=shown.__getitem__)
    else:rng.shuffle(order)
    return [shown[i] for i in order],[ids[i] for i in order]

def exhaustive(g):
    good=[p for p in permutations(range(len(g))) if all(j in g[i] for i,j in enumerate(p))]
    return [{p[i] for p in good} for i in range(len(g))] if good else None

def stats(g,u,v,which=None):
    c=Counter(correct=0,wrong=0,open=0,excluded=0,candidates=0)
    for i,s in enumerate(g):
        if which is not None and i not in which:continue
        t=v.index(u[i])
        c['excluded']+=t not in s
        c['candidates']+=len(s)
        c['open' if len(s)!=1 else 'correct' if t in s else 'wrong']+=1
    return c

def pack(g):return [sorted(s) for s in g] if g else None
