from forma.paths import *
import zipfile,urllib.request,sys,re
PINS={"toss/es-toolkit":"6c285e1866940c52bef3b69db70cfc05cb20331b","remeda/remeda":"800d4e823054b7ee999bc8b7c061f65b6be5805a","jashkenas/underscore":"5c1e5f686f8500af9c9d15614ed60289d6d35d6b","angus-c/just":"d8c5dd18941062d8db7e9310ecc8f53fd607df54"}
LOCAL=STATE/"focus"
OUT=HOME/"results/focus"
def path(repo):return LOCAL/"inert"/(repo.split("/")[-1]+".zip")
def fetch(i):
    repo=list(PINS)[i]
    f=path(repo)
    if not f.exists():
        url=f"https://codeload.github.com/{repo}/zip/{PINS[repo]}"
        raw=urllib.request.urlopen(url,timeout=40).read(32_000_001)
        require(len(raw)<=32_000_000,"Archive too large")
        atomic(f,raw)
    with zipfile.ZipFile(f)as z:
        names=[s.split("/",1)[1]for s in z.namelist()if s.endswith((".ts",".js"))]
        tests=[s for s in names if re.search(r"spec|test",s)]
        print(repo,len(names),len(tests),tests[:4],flush=True)
if __name__=="__main__":fetch(int(sys.argv[1]))
