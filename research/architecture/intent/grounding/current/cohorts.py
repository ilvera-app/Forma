from acquire import *
import duckdb
URL='https://huggingface.co/datasets/SWE-bench/SWE-bench_Multilingual/resolve/846e647b9f33c0b51b739d005d13d85493c9af09/data/test-00000-of-00001.parquet'
def multilingual():
    path=D/'multilingual.parquet'
    if not path.exists():subprocess.run(['curl.exe','-fsSL','--max-time','60',URL,'-o',path],check=True)
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='92abca7cb527b41a9f66d03a26ce441ff7319e3a49f985998fd56be4bb9b08b2'
    db=duckdb.connect()
    db.read_parquet(str(path)).create_view('multi')
    return db
def fresh():
    return multilingual().execute("""select repo,instance_id,base_commit,problem_statement,cast(created_at as timestamp)
        from multi qualify count(*) over (partition by repo)>=8 order by repo,instance_id""").fetchall()

def deepen(item):
    repo,commits=item
    path=directory(repo)
    if not path.exists():subprocess.run(['git','init','--bare','-q',path],check=True)
    assert git(repo,'rev-parse','--is-bare-repository').strip()==b'true'
    assert all(re.fullmatch('[a-f0-9]{40}',c) for c in commits)
    for count in (300,32,5):
        try:
            for j in range(0,len(commits),count):
                subprocess.run(['git','-C',path,'-c','credential.interactive=false','-c','fetch.unpackLimit=1','fetch',
                    '--no-auto-gc','-q','--depth=32','--no-tags','https://github.com/'+repo+'.git',*commits[j:j+count]],
                    timeout=300,check=True)
            break
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
            if count==5:return fetch(item)
    assert not available(repo,commits)
    git(repo,'update-ref','refs/forma/'+commits[0],commits[0])
    refs=''.join('update refs/forma/'+c+' '+c+'\n' for c in commits)
    subprocess.run(['git','-C',path,'update-ref','--stdin'],input=refs.encode(),check=True)
    print(repo,len(commits),'first sample depth',git(repo,'rev-list','--first-parent','--count','-32',commits[0]).decode().strip(),flush=True)
    return []
if __name__=='__main__':
    rows=fresh()+requests()
    print('cases',len(rows),flush=True)
    work=[(r,sorted({c for repo,_,c,_,_ in rows if repo==r})) for r in sorted(set(x[0] for x in rows))]
    with ThreadPoolExecutor(3) as pool:
        missing=sum(pool.map(deepen,sorted(work,key=lambda g:-len(g[1]))),[])
    assert not missing
