"""Custodian. Blind public inputs and separate answer records. No inference imports."""
from source import *
from collections import Counter,defaultdict

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=True,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def norm(value):
    return ''.join(re.findall(r'\w',str(value).lower()))
def plain(value):return ' '.join(str(value).lower().split())
def groups(table):
    title=tuple(plain(x) for x in table['header'])
    return (table['id'],fingerprint([title,sorted(fingerprint(row)for row in table['rows'])]),fingerprint(title),fingerprint(sorted(title)))
def put(path,obj):
    content=json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':'))
    if path.exists():assert path.read_text()==content
    else:
        with path.open('x') as out:out.write(content)
def split():
    source=load(D/'source.json')
    for path,b in source['files'].items():assert sha(RAW/Path(path).name)==b['sha']
    training=[set()for _ in range(5)]
    report={}
    for subset in ('train','dev','test'):
        tables={}
        ids={}
        with (RAW/f'{subset}.tables.jsonl').open('rb') as f:
            for t in map(json.loads,f):
                assert t['id'] not in tables
                g=groups(t)
                ids[t['id']]=g
                obj={k:t[k]for k in ('header','types','rows')}
                assert len(obj['header'])==len(obj['types'])
                assert all(len(row)==len(obj['header'])for row in obj['rows'])
                tables[t['id']]=obj
        public=[];grades=[];stats=Counter()
        with (RAW/f'{subset}.jsonl').open('rb') as f:
            for i,r in enumerate(map(json.loads,f)):
                uid=fingerprint([subset,i,r['question'],r['table_id']])
                g=[*ids[r['table_id']],norm(r['question'])]
                if subset=='train':
                    for s,k in zip(training,g):s.add(k)
                prior=[item in learned for learned,item in zip(training,g)]
                for k,match in zip(('table','contents','schema','schema_set','prompt'),prior):stats[k]+=match
                public.append(dict(id=uid,table=r['table_id'],request=r['question']))
                grades.append(dict(id=uid,target=r['sql'],prior=prior))
        assert len({r['id']for r in public})==len(public)
        paths={}
        for name,obj in [('public',public),('gold',grades),('relations',tables)]:
            p=RAW/f'{subset}-{name}.json'
            put(p,obj)
            paths[p.name]=sha(p)
        report[subset]=dict(n=len(public),tables=len(tables),hashes=paths,
                            training_overlap=None if subset=='train' else dict(stats))
        print(subset,len(public),len(tables),stats,flush=True)
    put(D/'partition.json',report)
if __name__=='__main__':
    assert __debug__
    split()
