from .focus_sources import LOCAL,OUT
from forma.paths import *
import sys,urllib.request,zipfile
PINS={"exercism/problem-specifications":"81954f93026566a011560c8ae3a9a58f18c6b0fd",
      "TheAlgorithms/Python":"9059f70e80e3be3c987b9e7c20d63f5053b0d440"}
def path(repo):return LOCAL/"inert"/(repo.split("/")[-1]+".zip")
def fetch(i):
    repo=list(PINS)[i]
    f=path(repo)
    if not f.exists():
        url=f"https://codeload.github.com/{repo}/zip/{PINS[repo]}"
        raw=urllib.request.urlopen(url,timeout=45).read(32_000_001)
        require(len(raw)<=32_000_000,"Archive too large")
        atomic(f,raw)
    with zipfile.ZipFile(f)as z:print(repo,len(z.namelist()),sha(f))
if __name__=="__main__":fetch(int(sys.argv[1]))
