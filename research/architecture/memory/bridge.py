"""Read-only bridge from the saved repository archive to the Chapter 1 event log."""
from pathlib import Path
import sys,json,hashlib,sqlite3,subprocess,tempfile
D=Path(__file__).resolve().parent
A=D.parent/'perception/audit'
ARCHIVE=D.parent/'perception/project/field/archive.sqlite'
sys.path.insert(0,str(D.parent/'foundation'))
from core import World
def sha(data):return hashlib.sha256(data).hexdigest()
def key(x):return sha(json.dumps(x,sort_keys=True).encode())
def read_blob(db,oid):
    b=db.execute('select data from objects where h=?',(oid,)).fetchone()[0]
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==oid
    return b
def build(artifacts=None):
    assert __debug__
    h=json.loads((A/'handoff.json').read_text())
    log=(A/'history.json').read_bytes()
    diff=(A/'edit.diff').read_bytes()
    assert sha(log)==h['history'] and sha(diff)==h['diff']
    db=sqlite3.connect(ARCHIVE.as_uri()+'?mode=ro',uri=True)
    records=[]
    last={}
    for n,rev,tree,digest,edges in db.execute('select n,rev,tree,hash,edges from revisions order by n'):
        tree=json.loads(tree)
        assert n==len(records) and key(tree)==digest
        graph=json.loads(edges)
        assert all(src in tree and dest in tree for src,dest in graph)
        changed={k:tree.get(k) for k in sorted(set(tree)|set(last)) if last.get(k)!=tree.get(k)}
        records.append(dict(commit=rev,change=changed,count=len(tree),graph=graph))
        last=tree
    assert h['commit']==records[-1]['commit']
    for i,entry in enumerate(h['events'],1):
        w=World.load(log.decode(),until=i)
        assert w.revision==entry['revision']==i and w.values[10]==key(entry['evidence'])
        assert w.values[17]==entry['confirm'] and w.values[14]==entry['apply']
    base=h['events'][0]['evidence']['manifest']
    patch=h['events'][1]['evidence']['manifest']
    assert key(patch)==h['events'][6]['evidence']['tree']
    mapped={}
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for rel,expected in base.items():
            dest=folder/rel
            assert folder.resolve() in dest.resolve().parents
            oid=last['examples/tutorial/'+rel][1]
            data=read_blob(db,oid)
            assert sha(data)==expected
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(data)
            mapped[rel]=[oid,expected]
        subprocess.run(['git','-c','core.autocrlf=false','apply','--no-index','--whitespace=nowarn','-'],input=diff.replace(b'\r\n',b'\n'),cwd=folder,check=True)
        recovered={}
        for name,expected in patch.items():
            data=(folder/name).read_bytes()
            if sha(data)!=expected:data=data.replace(b'\n',b'\r\n')
            assert sha(data)==expected,name
            recovered[name]=data
        source=recovered['flaskr/blog.py']
    db.close()
    traces=[x['evidence'] for x in h['events'] if 'span' in x['evidence']]
    spans=sorted({x['hash'] for x in traces})
    confirmed=[x for x in traces if x['hash']==sha(source)]
    a,b=confirmed[0]['span']
    print(len(records),'revisions;',len(last),'paths;',len(mapped),'matched originals;',len(recovered),'verified candidate files')
    print(len(h['events']),'events;',len(confirmed),'of',len(traces),'reader events with recovered source;',len(spans)-1,'other reader hashes')
    # The disposable fault copies were not retained. Treat literal substitutions
    # from the saved test driver as hypotheses and accept only exact hash matches.
    import ast,itertools
    driver=(A/'route.py').read_bytes()
    assert sha(driver)==h['events'][0]['evidence']['adapter']
    rules=[]
    for node in ast.walk(ast.parse(driver)):
        if (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
            and node.func.attr=='replace' and len(node.args)==2
            and all(isinstance(arg,ast.Constant) and type(arg.value) is str for arg in node.args)):
            rules.append(tuple(arg.value for arg in node.args))
    candidates={sha(source):source}
    for size in (1,2):
        for pair in itertools.permutations(rules,size):
            proposal=source.decode().replace(b'\r\n'.decode(),'\n')
            for old,new in pair:proposal=proposal.replace(old,new)
            for raw in (proposal.encode(),proposal.replace('\n','\r\n').encode()):
                if sha(raw) in spans:candidates[sha(raw)]=raw
    excerpts={}
    for event in traces:
        k=event['hash']
        if k not in candidates:continue
        assert key(patch|{event['file']:k})==event['source']
        lo,hi=event['span']
        excerpts[k]=dict(lines=candidates[k].decode().splitlines()[lo-1:hi],start=lo,method='patch' if k==sha(source) else 'verified replay of test substitutions')
    print(len(excerpts),'of',len(spans),'distinct reader versions recovered including test variants')
    if artifacts is not None:
        artifacts.update(candidates)
        for data in recovered.values():artifacts[sha(data)]=data
        for rel in mapped:
            data=retrieve(len(records),'examples/tutorial/'+rel)
            artifacts[sha(data)]=data
    result=dict(excerpts=excerpts,records=records,events=h['events'],goal=h['interpretation'],base=mapped,changes=h['events'][1]['evidence']['files'],
                source=source.decode().splitlines()[a-1:b],sourceHash=sha(source),span=[a,b],overlay=key(patch),commit=h['commit'])
    return result

def retrieve(index,name):
    db=sqlite3.connect(ARCHIVE.as_uri()+'?mode=ro',uri=True)
    row=db.execute('select tree,hash from revisions where n=?',(index-1,)).fetchone()
    if not row:raise ValueError('snapshot not found')
    tree=json.loads(row[0])
    assert key(tree)==row[1]
    result=read_blob(db,tree[name][1])
    db.close()
    return result
if __name__=='__main__':
    if len(sys.argv)==3:
        sys.stdout.buffer.write(retrieve(int(sys.argv[1]),sys.argv[2]))
    else:
        data=build()
        if (D/'template.html').exists():
            payload=json.dumps(data,separators=(',',':')).replace('<','\\u003c')
            page=(D/'template.html').read_text(encoding='utf8').replace('/*DATA*/',payload)
            (D/'explore.html').write_text(page,encoding='utf8')
