"""Public issues only. No PR texts, fixes or developer comments as prompts."""
from forma.paths import *
from evaluation.growth_source import REPOS as PREVIOUS,folder as cached
import subprocess,concurrent.futures,urllib.request,sys,re,time
P=STATE/"general-v2"
D=HOME/"results/general-v2"
NEW=["dateutil/dateutil","marshmallow-code/marshmallow","pallets/click","cpburnz/python-pathspec","pallets/itsdangerous","python-jsonschema/jsonschema","fabiocaccamo/python-benedict"]
REPOS=PREVIOUS+NEW
def pin(repo):return repo.replace("/","_")
def folder(repo):
    require(repo in REPOS,"repository")
    return cached(repo) if repo in PREVIOUS else P/"git"/(pin(repo)+".git")
def git(repo,args,stdin=None):
    return subprocess.run(["git","-C",str(folder(repo)),*args],capture_output=True,check=True,input=stdin,timeout=60).stdout
def acquire(repo):
    dest=folder(repo)
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        p=subprocess.run(["git","-c","credential.interactive=never","clone","--bare","--single-branch","-q","--no-tags","--depth=1600",
                    "https://github.com/"+repo+".git",str(dest)],env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GCM_INTERACTIVE="Never"),
                    capture_output=True,timeout=160)
        if p.returncode:return print(repo,p.returncode,flush=True)
    for page in [4,5,6]:
        file=P/"additional"/(pin(repo)+f"-{page}.json")
        if file.exists():continue
        url=f"https://api.github.com/repos/{repo}/issues?state=closed&per_page=100&page={page}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Forma-project-evaluation"}),timeout=16)as res:
                data=json.load(res)
            issues=[{k:t.get(k)for k in ["number","title","body","created_at","updated_at","closed_at"]}for t in data if "pull_request"not in t]
            seal(file,dict(items=len(data),issues=issues))
            if len(data)<100:break
            time.sleep(.5)
        except Exception as e:
            print(repo,page,str(e)[:50],flush=True)
            break
    print(repo,"done",flush=True)
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(acquire,REPOS))
