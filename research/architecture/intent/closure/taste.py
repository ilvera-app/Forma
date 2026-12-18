"""Gate D intake. Assesses submitted evidence, never generates judgments or preferences."""
from pathlib import Path
import hashlib,json,random
from collections import Counter
D=Path(__file__).resolve().parent
axes=('craft','fit','liking')
options=('A','B','tie','skip')
def require(test,reason):
    if not test:raise ValueError(reason)
def digest(b):return hashlib.sha256(b).hexdigest()
def record(x):return json.dumps(x,sort_keys=True,ensure_ascii=False).encode()
def prepare(cohort,seed):
    require(cohort.get('model_digest') and cohort.get('training_projects') is not None,'missing training provenance')
    rows=cohort['cases']
    require(len(rows)>=60 and len(set(x['project'] for x in rows))>=6,'small cohort')
    require(not set(cohort['training_projects'])&set(x['project'] for x in rows),'training project overlap')
    require(len(set(x['id'] for x in rows))==len(rows),'duplicate id')
    seen=set()
    public=[]
    secret={}
    rng=random.Random(seed)
    for x in rows:
        require(x['kind'] in ('code','visual') and x['brief'].strip(),'missing domain or brief')
        pair=x['alternatives']
        require(len(pair)==2 and all(isinstance(s,str) and s.strip() for s in pair) and pair[0]!=pair[1],'invalid pair')
        k=tuple(sorted(pair))
        require(k not in seen,'duplicate pair')
        seen.add(k)
        require(type(x.get('outside_style')) is bool,'missing style flag')
        require(all(type(x['model'].get(a))==int and x['model'][a] in (0,1) for a in axes),'missing prediction')
        require(all(type(x.get(a))==int and x[a] in (0,1) for a in ('popularity','convention')),'missing comparator')
        flip=rng.randrange(2)
        token=digest(record([seed,x['id'],k]))
        secret[token]=[x['id'],flip]
        public.append(dict(token=token,kind=x['kind'],brief=x['brief'],A=pair[flip],B=pair[1-flip]))
    rng.shuffle(public)
    return public,secret

def freeze(path,folder,seed):
    folder=Path(folder)
    public,secret=prepare(json.loads(Path(path).read_text(encoding='utf8')),seed)
    folder.mkdir(exist_ok=False)
    (folder/'private.json').write_bytes(record(dict(source=digest(Path(path).read_bytes()),seed=seed,order=secret)))
    (folder/'blind.json').write_bytes(record(public))
    (folder/'blank.json').write_bytes(record(dict(origin='',reviewer='',rows=[
        dict(token=x['token'],craft='',fit='',liking='') for x in public])))
    return digest((folder/'private.json').read_bytes())

def score(path,folder,votes,pinned):
    private=(folder/'private.json').read_bytes()
    require(digest(private)==pinned,'changed trial lock')
    lock=json.loads(private)
    require(digest(path.read_bytes())==lock['source'],'changed cohort')
    data=json.loads(path.read_bytes())
    public,secret=prepare(data,lock['seed'])
    require(secret==lock['order'] and (folder/'blind.json').read_bytes()==record(public),'changed blinding')
    require(votes.get('origin')=='human' and votes.get('reviewer','').strip(),'human provenance required')
    rows=votes['rows']
    require(len(rows)==len(secret) and {r['token'] for r in rows}==set(secret),'incomplete or duplicated judgments')
    source={x['id']:x for x in data['cases']}
    counts={a:Counter(n=0,correct=0,tie=0,skip=0,popularity=0,convention=0) for a in axes}
    projects=set()
    kinds=set()
    off=0
    for v in rows:
        name,flip=secret[v['token']]
        x=source[name]
        for a in axes:
            answer=v[a]
            require(answer in options,'invalid or absent judgment')
            c=counts[a]
            if answer in ('tie','skip'):
                c[answer]+=1
                continue
            actual=(answer=='B')^flip
            c['n']+=1
            c['correct']+=int(actual==x['model'][a])
            c['popularity']+=int(actual==x['popularity'])
            c['convention']+=int(actual==x['convention'])
            if a=='liking':
                projects.add(x['project'])
                kinds.add(x['kind'])
                off+=int(x['outside_style'])
    c=counts['liking']
    numerical=(c['n']>=60 and len(projects)>=6 and len(kinds)==2 and off>0 and
               10*c['correct']>=7*c['n'] and 10*(c['correct']-max(c['popularity'],c['convention']))>=c['n'])
    return dict(counts=counts,projects=len(projects),domains=sorted(kinds),outside_style=off,
                numerical_threshold=numerical,independent_provenance_review_required=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('cohort',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--seed',type=int)
    parser.add_argument('--votes',type=Path)
    parser.add_argument('--lock')
    args=parser.parse_args()
    if args.votes:
        print(json.dumps(score(args.cohort,args.folder,json.loads(args.votes.read_bytes()),args.lock),indent=2))
    else:
        require(args.seed is not None,'supply a private randomization seed')
        print(freeze(args.cohort,args.folder,args.seed))
