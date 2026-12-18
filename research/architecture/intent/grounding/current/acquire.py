"""Fetch only recorded base commits into isolated bare repositories, without checkout."""
from pathlib import Path
import sys,subprocess,re,hashlib,json,time
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from data import reader

def directory(repo):
    assert re.fullmatch(r'[\w.-]+/[\w.-]+',repo)
    return D.parent/'snapshots'/(repo.split('/')[1]+'.git')

def git(repo,*args):
    return subprocess.check_output(['git','-C',str(directory(repo)),*args])

def requests():
    db=reader()
    rows=db.execute("select repo,instance_id,base_commit,problem_statement,cast(created_at as timestamp) from verified order by repo,instance_id").fetchall()
    db.close()
    assert len(rows)==500
    return rows

def available(repo,commits):
    proc=subprocess.run(['git','-C',directory(repo),'cat-file','--batch-check=%(objecttype)'],
        input=('\n'.join(commits)+'\n').encode(),stdout=subprocess.PIPE,check=True)
    return [c for c,r in zip(commits,proc.stdout.splitlines(),strict=True) if r!=b'commit']

def fetch(entry):
    repo,commits=entry
    path=directory(repo)
    if not path.exists():subprocess.run(['git','init','--bare','-q',path],check=True)
    assert git(repo,'rev-parse','--is-bare-repository').strip()==b'true'
    assert all(re.fullmatch('[a-f0-9]{40}',c) for c in commits)
    for size in (250,24,4):
        pending=available(repo,commits)
        if not pending:break
        for start in range(0,len(pending),size):
            cmd=['git','-C',path,'-c','credential.interactive=false','-c','fetch.unpackLimit=1','fetch','--no-auto-gc',
                 '--depth=1','--no-tags','-q','https://github.com/'+repo+'.git',*pending[start:start+size]]
            try:subprocess.run(cmd,timeout=240,check=True,stdout=subprocess.DEVNULL)
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired):break
    missing=available(repo,commits)
    if not missing:
        refs=''.join('update refs/forma/'+c+' '+c+'\n' for c in commits)
        subprocess.run(['git','-C',path,'update-ref','--stdin'],input=refs.encode(),check=True)
    print(repo,'ready',len(commits)-len(missing),'missing',len(missing),flush=True)
    return missing
if __name__=='__main__':
    rows=requests()
    work=[(r,sorted({c for repo,_,c,_,_ in rows if repo==r})) for r in sorted(set(x[0] for x in rows))]
    with ThreadPoolExecutor(3) as pool:
        missing=sum(pool.map(fetch,sorted(work,key=lambda g:-len(g[1]))),[])
    if missing:raise RuntimeError(missing)
