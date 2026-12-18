import json,subprocess,os,re
AI=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/')
libs=json.load(open(AI+'rb1/libs.json'))['libs']
out={}
for l in libs:
    n=l['name']; pj=json.load(open(AI+f'rb1/repos/{n}/package/package.json'))
    r=pj.get('repository'); url=r.get('url') if isinstance(r,dict) else r
    if not url: out[n]='none'; continue
    url=re.sub(r'^git\+','',url); url=url.replace('git://','https://').replace('http://','https://')
    if re.match(r'^[\w.-]+/[\w.-]+$',url): url='https://github.com/'+url
    if url.startswith('github:'): url='https://github.com/'+url[7:]
    d=AI+'cp1/ext/repos/'+n
    if os.path.exists(d): out[n]='have'; continue
    env=dict(os.environ,GIT_TERMINAL_PROMPT='0')
    p=subprocess.run(['git','clone','--depth','1','-q',url,d],capture_output=True,text=True,env=env,timeout=120)
    out[n]=('ok ' if p.returncode==0 else 'FAIL '+p.stderr[:100])+url
    print(n,out[n],flush=True)
json.dump(out,open(AI+'cp1/out/clone.json','w'),indent=1)
