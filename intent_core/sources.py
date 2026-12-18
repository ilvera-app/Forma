"""Mine public issue histories without checking out or importing projects."""
import subprocess,sys,re,os,json,time,urllib.request,urllib.error,concurrent.futures,datetime
from forma.paths import *
STORE=STATE/"intent_core"
OUT=HOME/"results/intent_core"
DEV=["more-itertools/more-itertools","python-humanize/humanize","python-semver/python-semver"]
HOLD=["andialbrecht/sqlparse","Python-Markdown/markdown","pypa/packaging","mahmoud/boltons",
      "python-attrs/attrs","pallets/click","jmespath/jmespath.py","tartley/colorama",
      "python-jsonschema/jsonschema","dateutil/dateutil","dbader/schedule","pallets/markupsafe",
      "jsvine/markovify","ndri/python-benedict","python-babel/babel"]
ALL=DEV+HOLD

def slug(repo):
    require(repo in ALL,"Unknown repo")
    return repo.replace("/","_")

def directory(repo):return STORE/"git"/(slug(repo)+".git")
def cache(repo,page):return STORE/"issues"/(slug(repo)+f"-{page}.json")

def clone(repo):
    dest=directory(repo)
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():return
    try:
        p=subprocess.run(["git","-c","credential.interactive=never","clone","--bare","--single-branch","--quiet",
             "--no-tags","https://github.com/"+repo+".git",str(dest)],
             check=False,capture_output=True,timeout=140,env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GCM_INTERACTIVE="Never"))
        print(slug(repo),p.returncode,flush=True)
    except subprocess.TimeoutExpired:print("timeout",slug(repo),flush=True)

def get(repo,page):
    dest=cache(repo,page)
    if dest.exists():return
    url=f"https://api.github.com/repos/{repo}/issues?state=closed&per_page=100"+(f"&page={page}"if page>1 else "")
    req=urllib.request.Request(url,headers={"User-Agent":"Forma-local-software-evaluation/1"})
    try:
        with urllib.request.urlopen(req,timeout=24)as res:
            data=json.load(res)
            budget=res.headers.get("x-ratelimit-remaining","?")
        rows=[{k:x.get(k)for k in ("number","title","body","created_at","updated_at","closed_at","state_reason")} for x in data if not x.get("pull_request")]
        seal(dest,dict(url=url,items=len(data),issues=rows))
        print(slug(repo),page,len(rows),budget,flush=True)
    except Exception as e:print(slug(repo),page,type(e).__name__,getattr(e,"code",""),flush=True)

def git(repo,args,stdin=None,limit=90):
    return subprocess.run(["git","-C",str(directory(repo)),*args],input=stdin,check=True,
             capture_output=True,timeout=limit).stdout

if __name__=="__main__":
    if sys.argv[1]=="clone":
        with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(clone,ALL))
    else:
        page=int(sys.argv[1])
        for r in ALL:
            if page>1 and (not cache(r,page-1).exists()or read(cache(r,page-1))["items"]<100):continue
            get(r,page)
            time.sleep(.35)
