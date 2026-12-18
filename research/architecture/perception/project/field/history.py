import ast,hashlib,json,os,subprocess,sys,tempfile,time,sqlite3,statistics,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
assert __debug__ and hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'protocol.sha256').read_text().strip()
def git(*args):
    return subprocess.check_output(['git','--git-dir='+str(D/'history.git'),*args])
tip='2c1b30d0503cfb064f1cb252e6614a06915a362a'
def revisions():
    revs=git('rev-list','--first-parent','-100',tip).decode().split()[::-1]
    assert len(revs)==100
    return revs
def full(rev):
    out={}
    for s in git('ls-tree','-rz',rev).split(b'\0')[:-1]:
        meta,name=s.decode().split('\t',1)
        mode,kind,h=meta.split()
        assert kind=='blob'
        out[name]=[mode,h]
    return out
def apply(old,a,b):
    result=old.copy()
    data=git('diff-tree','--raw','--no-commit-id','--no-renames','-r','-z',a,b).split(b'\0')[:-1]
    for line,name in zip(data[::2],data[1::2],strict=True):
        prev,mode,oi,ni,status=line[1:].decode().split()
        name=name.decode()
        if status=='A':assert name not in result
        else:assert old[name]==[prev,oi]
        if status=='D':del result[name]
        else:result[name]=[mode,ni]
    return result
def oid(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def digest(tree):
    return hashlib.sha256(json.dumps(tree,sort_keys=True).encode()).hexdigest()
def module(path):
    return path[4:-3].replace('/','.').removesuffix('.__init__')
def imports(path,source):
    package=module(path) if path.endswith('/__init__.py') else module(path).rpartition('.')[0]
    names=set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node,ast.Import):
            names.update(x.name for x in node.names)
        if isinstance(node,ast.ImportFrom):
            q='.'*node.level+(node.module or '')
            name=importlib.util.resolve_name(q,package) if node.level else q
            names.add(name)
            names.update(name+'.'+x.name for x in node.names)
    return sorted(names)
def graph(tree,blobs,cache):
    modules={module(k):k for k in tree if k.startswith('src/flask/') and k.endswith('.py')}
    edges=[]
    for name,p in modules.items():
        h=tree[p][1]
        if (p,h) not in cache:cache[p,h]=imports(p,blobs[h])
        edges.extend((p,modules[t]) for t in cache[p,h] if t in modules and t!=name)
    return sorted(edges)
def hydrate(db,tree,blobs):
    todo=set(h for _,h in tree.values())-blobs.keys()
    if not todo:return
    got=subprocess.check_output(['git','--git-dir='+str(D/'history.git'),'cat-file','--batch'],input=('\n'.join(todo)+'\n').encode())
    i=0
    for h in todo:
        j=got.index(b'\n',i)
        ident,kind,count=got[i:j].decode().split()
        data=got[j+1:j+1+int(count)]
        assert ident==oid(data)==h and kind=='blob'
        blobs[h]=data
        db.execute('replace into objects values(?,?)',(h,data))
        i=j+2+len(data)
def make_archive(db):
    db.executescript('create table objects(h primary key,data);create table revisions(n integer primary key,rev,tree,hash,edges,metrics);')
def worker(path,limit,interrupt):
    db=sqlite3.connect(path)
    blobs={}
    for h,data in db.execute('select * from objects'):
        if oid(data)==h:blobs[h]=data
        else:print('rejected damaged object',h,flush=True)
    rows=db.execute('select n,rev,tree,hash from revisions order by n').fetchall()
    revs=revisions()
    cache={}
    for n,rev,s,h in rows:
        tree=json.loads(s)
        assert n<len(revs) and revs[n]==rev and digest(tree)==h
        hydrate(db,tree,blobs)
        graph(tree,blobs,cache)
    db.commit()
    for n in range(len(rows),limit):
        rev=revs[n]
        t=time.perf_counter()
        tree=apply(tree,revs[n-1],rev) if n else full(rev)
        dt=time.perf_counter()-t
        t=time.perf_counter()
        ref=full(rev)
        ft=time.perf_counter()-t
        assert tree==ref
        hydrate(db,tree,blobs)
        t=time.perf_counter()
        edges=graph(tree,blobs,cache)
        warm=time.perf_counter()-t
        t=time.perf_counter()
        cold=graph(ref,blobs,{})
        baseline=time.perf_counter()-t
        assert edges==cold
        metrics=[len(tree),len(edges),*(round(1000*i,4) for i in (dt,ft,warm,baseline))]
        db.execute('insert into revisions values(?,?,?,?,?,?)',(n,rev,json.dumps(tree),digest(tree),json.dumps(edges),json.dumps(metrics)))
        if interrupt and n==49:os._exit(37)
        db.commit()
        if (n+1)%20==0:print('verified',n+1,flush=True)
    db.close()
def main():
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'memory.sqlite'
        db=sqlite3.connect(path)
        make_archive(db)
        db.close()
        for i in range(2):
            p=subprocess.run([sys.executable,'-B',__file__,str(path),str(i)])
            assert p.returncode==(37 if i==0 else 0)
            if i==0:
                db=sqlite3.connect(path)
                assert db.execute('select count(*) from revisions').fetchone()[0]==49
                db.execute("update objects set data=x'00' where rowid=1")
                db.commit()
                db.close()
        db=sqlite3.connect(path)
        blobs=dict(db.execute('select * from objects'))
        assert all(oid(v)==k for k,v in blobs.items())
        report=[]
        previous=None
        for n,rev,s,h,e,m in db.execute('select * from revisions order by n'):
            tree=json.loads(s)
            assert all(v in blobs for mode,v in tree.values())
            if n:
                assert previous!=(rev,h)
                assert not accept(previous,rev,tree)
            previous=(rev,h)
            assert accept(previous,rev,tree)
            report.append(dict(n=n,rev=rev,metrics=json.loads(m),tree=h))
        assert len(report)==100
        db.close()
        (D/'archive.sqlite').write_bytes(path.read_bytes())
        (D/'history.json').write_text(json.dumps(report,indent=1))
        print('files, edges, Git delta ms, Git full ms, incremental parse ms, full parse ms')
        for col in zip(*(row['metrics'] for row in report[1:])):
            print(min(col),round(statistics.median(col),3),max(col))
        print('total files',sum(r['metrics'][0] for r in report),'blobs',len(blobs),'archive bytes',path.stat().st_size)
def accept(ticket,rev,tree):return ticket==(rev,digest(tree))
if __name__=='__main__':
    if len(sys.argv)==1:main()
    else:worker(sys.argv[1],100,sys.argv[2]=='0')

