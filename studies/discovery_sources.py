"""Inert archives for induction and external evaluation."""
from forma.paths import *
import zipfile,urllib.request,sys
LOCAL=STATE/"discovery"
OUT=HOME/"results/discovery"
PINS={"microsoft/prose-benchmarks":"8e3349ae8575c2615926b76170b287b6dddb5a73","sygus-org/benchmarks":"13c8deb68a873635879c9a69bc78caebd340f646"}
def path(i):return LOCAL/f"source-{i}.zip"
def fetch(i):
    name=list(PINS)[i]
    f=path(i)
    if not f.exists():
        link=f"https://codeload.github.com/{name}/zip/{PINS[name]}"
        with urllib.request.urlopen(link,timeout=60)as resp:
            raw=resp.read(110000001)
        require(len(raw)<=110000000,"Large archive")
        atomic(f,raw)
    with zipfile.ZipFile(f)as z:
        print(name,len(z.namelist()),f.stat().st_size,sha(f))
if __name__=="__main__":fetch(int(sys.argv[1]))
