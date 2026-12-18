from verify import *
import ast,re,time,base64,sys,zlib,statistics
D=Path(__file__).resolve().parent
def changes(root,n):
    p=root/'flaskr'
    b=p/'posts.py'
    if n==0:return
    if n==1:
        (p/'blog.py').rename(b)
        a=p/'__init__.py'
        a.write_text(a.read_text().replace('from . import blog','from . import posts as blog'))
    s=b.read_text()
    if n==2:s=s.replace('get_post','find_article')
    if n==3:
        s=s.replace('if not title:', 'if len(title) == 0:').replace('    post = get_post(id)','    post = find_article(id)')
        s=s.replace('    return post\n','    result = post\n    return result\n')
    if n==4:
        start=s.index('            db = get_db()',s.index('def update(id):'))
        end=s.index('            return redirect',start)
        body='\n'.join(line[8:] for line in s[start:end].splitlines())
        (p/'storage.py').write_text('from .db import get_db\n\ndef save_edit(id, title, body):\n'+body+'\n')
        s='from .storage import save_edit\n'+s[:start]+'            save_edit(id, title, body)\n'+s[end:]
    if n==5:(p/'alternative.py').write_bytes((p/'storage.py').read_bytes())
    if n==6:
        body=(p/'storage.py').read_text().split('def save_edit(id, title, body):\n')[1]
        s=s.replace('from .storage import save_edit\n','').replace('            save_edit(id, title, body)\n',''.join('        '+line+'\n' for line in body.splitlines()))
        for name in ('storage.py','alternative.py'):(p/name).unlink()
    b.write_text(s)
def parse(name,data):
    deps=set()
    funcs={}
    if name.endswith('.py'):
        tree=ast.parse(data)
        for x in ast.walk(tree):
            if isinstance(x,ast.ImportFrom) and x.level==1:
                deps.update('flaskr/'+m+'.py' for m in ([x.module] if x.module else [a.name for a in x.names]))
            if isinstance(x,ast.FunctionDef):
                key=x.name
                x.name='_'
                funcs[key]=sha(ast.dump(x,include_attributes=False).encode())
            if isinstance(x,ast.Constant) and type(x.value)==str:
                if x.value.endswith('.html'):deps.add('flaskr/templates/'+x.value)
                if x.value=='schema.sql':deps.add('flaskr/schema.sql')
    if name.endswith('.html'):
        deps.update('flaskr/templates/'+v for v in re.findall(r'extends [\x22\x27]([^\x22\x27]+)',data.decode()))
    return [sorted(deps),funcs]
def index(data,cache):
    result={}
    for name,v in data.items():
        k=name+sha(v)
        if k not in cache:cache[k]=parse(name,v)
        result[name]=cache[k]
    return result

def closure(idx):
    seen=set()
    todo=['flaskr/__init__.py']
    while todo:
        name=todo.pop()
        if name in seen:continue
        seen.add(name)
        todo.extend(idx[name][0])
    return seen

def analyze(root,n):
    state=root.parent/'memory.json'
    memory=json.loads(state.read_text()) if state.exists() else dict(blobs={},revs=[],cache={})
    data=files(root)
    mapping=manifest(root)
    version=revision(root)
    old=memory['revs'][-1]['mapping'] if n else {}
    for name,b in data.items():memory['blobs'][mapping[name]]=base64.b64encode(b).decode()
    changed=sorted(k for k in mapping.keys()|old.keys() if mapping.get(k)!=old.get(k))
    assert changed and len(memory['revs'])==n
    cold=[];warm=[]
    cache=memory['cache']
    for _ in range(10):
        existing=cache.copy()
        t=time.perf_counter_ns()
        ref=index(data,{})
        cold.append(time.perf_counter_ns()-t)
        t=time.perf_counter_ns()
        idx=index(data,existing)
        warm.append(time.perf_counter_ns()-t)
        assert ref==idx
    memory['cache']=existing
    reachable=closure(idx)
    required={'flaskr/'+x for x in ['__init__.py','auth.py','db.py','templates/base.html','templates/blog/update.html','templates/blog/index.html','posts.py' if n else 'blog.py']}
    if n in (4,5):required.add('flaskr/storage.py')
    assert required<=reachable and 'flaskr/alternative.py' not in reachable
    groups={}
    for file,(_,names) in idx.items():
        for name,h in names.items():groups.setdefault(h,[]).append(file+'#'+name)
    duplicates=[g for g in groups.values() if len(g)>1]
    if n==5:assert any(len(g)==2 and all(i.endswith('#save_edit') for i in g) for g in duplicates)
    memory['revs'].append(dict(revision=version,mapping=mapping,changed=changed,duplicates=duplicates,
          dependencies=sorted(reachable),cold_us=statistics.median(cold)/1000,warm_us=statistics.median(warm)/1000))
    state.write_text(encode(memory))
    saved=json.loads(state.read_text())
    for item in saved['revs']:
        restored={k:base64.b64decode(saved['blobs'][h]) for k,h in item['mapping'].items()}
        assert {k:sha(b) for k,b in restored.items()}==item['mapping']
        assert sha(encode(item['mapping']).encode())==item['revision']
    print('revision',n,'files',len(mapping),'changed',changed,'duplicate groups',duplicates,flush=True)
if __name__=='__main__':analyze(Path.cwd(),int(sys.argv[1]))
