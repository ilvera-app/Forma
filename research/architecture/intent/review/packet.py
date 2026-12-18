"""Pin the exact outcomes delivered for blinded review. Operates locally, sends nothing."""
from pathlib import Path
import sys,json,secrets,hashlib,shutil
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'closure'))
import taste

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):
    return json.loads(p.read_bytes())
def require(x,reason):
    if not x:raise ValueError(reason)
def pictures(folder,rows):
    root=folder.resolve(strict=True)
    names={}
    pairs=set()
    for r in rows:
        require(set(r)=={'token','kind','A','B','brief'},'unexpected fields')
        if r['kind']=='visual':
            pair=[]
            for name in (r['A'],r['B']):
                require(name==Path(name).name and name not in ('blind.json','blank.json'),'expected a simple neutral file name')
                p=(root/name).resolve(strict=True)
                require(p.parent==root and p.is_file(),'missing or linked outside study')
                names[name]=digest(p)
                pair.append(names[name])
            require(len(set(pair))==2 and tuple(sorted(pair)) not in pairs,'duplicate visual content')
            pairs.add(tuple(sorted(pair)))
    return names

def freeze(cohort,source,trial):
    # Existing frozen model + comparator predictions supplied by the experimenter.
    data=load(cohort)
    require({r['kind'] for r in data['cases']}=={'code','visual'},'missing domain')
    require(any(r['outside_style'] for r in data['cases']),'missing departure')
    seed=secrets.randbits(128)
    rows,_=taste.prepare(data,seed)
    names=pictures(source,rows)
    prior=taste.freeze(cohort,trial,seed)
    out=trial/'public'
    out.mkdir()
    for name in ('blind.json','blank.json'):shutil.copyfile(trial/name,out/name)
    for name,h in names.items():
        shutil.copyfile(source/name,out/name)
        require(digest(out/name)==h,'changed artifact')
    lock=dict(study=prior,grader=digest(Path(taste.__file__)),wrapper=digest(Path(__file__)),
              files={p.name:digest(p) for p in out.iterdir()})
    file=trial/'receipts.json'
    file.write_bytes(taste.record(lock))
    return digest(file)

def score(cohort,trial,votes,expected):
    p=trial/'receipts.json'
    require(digest(p)==expected,'wrong trial')
    lock=load(p)
    require(lock['grader']==digest(Path(taste.__file__)) and lock['wrapper']==digest(Path(__file__)),'changed code')
    folder=trial/'public'
    require({p.name:digest(p) for p in folder.iterdir()}==lock['files'],'changed review packet')
    require(digest(folder/'blind.json')==digest(trial/'blind.json'),'changed blinding')
    report=taste.score(cohort,trial,load(votes),lock['study'])
    report['decisive_per_axis']={axis:stat['n'] for axis,stat in report['counts'].items()}
    report['release']=False
    return report

if __name__=='__main__':
    mode,*args=sys.argv[1:]
    if mode=='freeze':print(freeze(*map(Path,args)))
    elif mode=='score':print(json.dumps(score(*map(Path,args[:-1]),args[-1]),indent=2))
    else:raise ValueError('freeze or score')
