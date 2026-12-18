"""Fresh public reports for the already specified policy. No solutions or comments."""
from .general2_sources import *
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Forma-project-evaluation"}),timeout=15)as res:
        return json.load(res)
def acquire():
    available=fetch("https://api.github.com/rate_limit")["resources"]["core"]
    print(available,flush=True)
    budget=min(40,available["remaining"]-3)
    queue=[]
    for repo in REPOS:
        files=[f for sub in ("reports","additional","beyond")for f in (P/sub).glob(pin(repo)+"-*.json")]
        last=max(files,key=lambda p:int(p.stem.split("-")[-1]))
        if read(last)["items"]==100:queue.append((repo,int(last.stem.split("-")[-1])+1))
    while queue and budget>0:
        repo,page=queue.pop(0)
        file=P/"beyond"/(pin(repo)+f"-{page}.json")
        url=f"https://api.github.com/repos/{repo}/issues?state=closed&per_page=100&page={page}"
        budget-=1
        try:data=fetch(url)
        except Exception as e:
            print(repo,page,str(e)[:90],flush=True)
            if getattr(e,"code",None)in (429,403):break
            continue
        issues=[{k:t.get(k)for k in ["number","title","body","created_at","updated_at","closed_at"]}for t in data if "pull_request"not in t]
        seal(file,dict(items=len(data),issues=issues))
        if len(data)==100:queue.append((repo,page+1))
        print(repo,page,len(issues),flush=True)
        time.sleep(.65)
if __name__=="__main__":acquire()
