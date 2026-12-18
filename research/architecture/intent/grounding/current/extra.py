from source import *
def holdout():
    return multilingual().execute("""select repo,instance_id,base_commit,problem_statement,cast(created_at as timestamp)
        from multi qualify count(*) over (partition by repo)<8 order by repo,instance_id""").fetchall()
def prepare(item):
    repo,rows=item
    missing=deepen((repo,sorted(set(r[2] for r in rows))))
    assert not missing
    subprocess.run([sys.executable,'-B',__file__,repo],check=True)
if __name__=='__main__':
    rows=holdout()
    if len(sys.argv)>1:
        import source
        source.cache=D/'unseen'
        source.cache.mkdir(exist_ok=True)
        process(sys.argv[1],[r for r in rows if r[0]==sys.argv[1]],{})
    else:
        entries=sorted([(repo,[r for r in rows if r[0]==repo]) for repo in {r[0] for r in rows}],key=lambda t:-len(t[1]))
        assert len(entries)==23 and len(rows)==98
        with ThreadPoolExecutor(3) as pool:list(pool.map(prepare,entries))
