"""Public measured configuration data. No external code is imported or trained upon."""
from forma.paths import *
import urllib.request,concurrent.futures,hashlib
REF="86b9b400de60075061452d2ed1eb0b82fe7def0f"
DIR=STATE/"neural_core"/"measured"
NAMES=["Apache","BDBC","BDBJ","LLVM","SQL","x264"]
def get(name):
    url=f"https://raw.githubusercontent.com/DeepPerf/DeepPerf/{REF}/Data/{name}_AllNumeric.csv"
    f=DIR/(name+".csv")
    if not f.exists():
        with urllib.request.urlopen(url,timeout=40)as r:raw=r.read()
        atomic(f,raw)
    return dict(name=name,sha=sha(f),url=url)
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4)as pool:items=list(pool.map(get,NAMES))
    seal(HOME/"results/neural_core/sources.json",items)
    for r in items:
        f=DIR/(r["name"]+".csv")
        print(r["name"],f.read_bytes().splitlines()[0][:130],len(f.read_bytes().splitlines()))
