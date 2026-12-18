from history import *
import dis,types
db=sqlite3.connect((D/'archive.sqlite').as_uri()+'?mode=ro',uri=True)
seen={}
def byte_imports(path,blob):
    parts=path.split('/')[1:-1]
    ref=set()
    def walk(code):
        ops=list(dis.get_instructions(code))
        for j,op in enumerate(ops):
            if op.opname!='IMPORT_NAME':continue
            depth,names=ops[j-2].argval,ops[j-1].argval
            package=parts[:len(parts)-depth+1] if depth else []
            base='.'.join(package+([op.argval] if op.argval else []))
            ref.add(base)
            for name in names or ():ref.add(base+'.'+name)
        for obj in code.co_consts:
            if isinstance(obj,types.CodeType):walk(obj)
    walk(compile(blob,path,'exec'))
    return ref
count=0
changes=0
prev=None
rows=[]
for n,rev,s,h,e,m in db.execute('select * from revisions order by n'):
    tree=json.loads(s)
    modules={module(p):p for p in tree if p.startswith('src/flask/') and p.endswith('.py')}
    links=set()
    for name,p in modules.items():
        key=tree[p][1]
        if (p,key) not in seen:
            blob=db.execute('select data from objects where h=?',(key,)).fetchone()[0]
            seen[p,key]=byte_imports(p,blob)
        links.update((p,modules[k]) for k in seen[p,key] if k in modules and k!=name)
    actual=set(map(tuple,json.loads(e)))
    assert links==actual,(n,links-actual,actual-links)
    count+=len(links)
    if prev:
        changes+=sum(tree.get(p)!=prev.get(p) for p in set(tree)|set(prev))
    prev=tree
    a,b,x,y,u,v=json.loads(m)
    if n:rows.append((x+u,y+v))
print('independent bytecode edges across revisions',count,'unique source versions',len(seen),'file transitions',changes)
for col in zip(*rows):print('Git plus parse median/worst ms',round(statistics.median(col),2),round(max(col),2))
print('distinct roots',db.execute('select count(distinct hash) from revisions').fetchone()[0])
