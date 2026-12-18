from .field_sources import *
import time
def cache(repo,page):
    return BASE/"issues"/(repo.replace("/","_")+f"-{page}.json")
def fetch(repo):
    if not folder(repo).exists():acquire(repo)
    if not folder(repo).exists():return
    for page in [1,2,3]:
        file=cache(repo,page)
        if file.exists():continue
        url=f"https://api.github.com/repos/{repo}/issues?state=closed&per_page=100"+(f"&page={page}"if page>1 else "")
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Forma-project-evaluation"}),timeout=14)as res:
                data=json.load(res)
            issues=[{k:t.get(k)for k in ["number","title","body","created_at","updated_at","closed_at"]}for t in data if "pull_request"not in t]
            seal(file,dict(items=len(data),issues=issues))
            print(repo,page,len(issues),flush=True)
            if len(data)<100:return
            time.sleep(.5)
        except Exception as e:
            print(repo,page,str(e)[:50],flush=True)
            return
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(fetch,REPOS))
