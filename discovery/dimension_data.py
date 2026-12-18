"""Data owner. Download numerical observations only. Never fetch equations."""
from forma.paths import *
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import urllib.request as url, gzip, time, io, re, secrets

P=STATE/"dimensions"
D=HOME/"results/dimensions"
ROOT="https://raw.githubusercontent.com/EpistasisLab/pmlb/master/"
OTHER=["218_house_8L","225_puma8NH","227_cpu_small","522_pm10","529_pollen","537_houses","547_no2","666_rmftsa_ladata"]

def fetch(name):
    require(re.fullmatch(r"[a-zA-Z0-9_]+",name),"name")
    path=P/"raw"/(name+".npz")
    if path.exists():return
    for attempt in range(3):
        try:
            src="datasets/"+name+"/"+name+".tsv.gz"
            for root in ["https://media.githubusercontent.com/media/EpistasisLab/pmlb/master/",ROOT]:
                try:
                    with url.urlopen(root+src,timeout=22) as remote, gzip.GzipFile(fileobj=remote) as f:
                        header=f.readline().split()
                        require(header[-1]==b"target","bad columns")
                        rows=np.loadtxt([f.readline()for _ in range(3000)])
                    break
                except Exception:
                    if root==ROOT:raise
            require(np.isfinite(rows).all() and len(rows)>=500 and rows.shape[1]==len(header),"bad data")
            buf=io.BytesIO()
            np.savez_compressed(buf,rows=rows)
            atomic(path,buf.getvalue())
            return
        except Exception as e:
            if attempt==2:print(name,str(e),flush=True);return
            time.sleep(2)
def prepare():
    f=P/"manifest.json"
    if not f.exists():
        lines=url.urlopen(ROOT+"pmlb/all_summary_stats.tsv",timeout=12).read().decode().splitlines()
        names=[s.split("\t")[0]for s in lines if s.startswith("feynman_")]
        require(len(names)==119,"unexpected inventory")
        seal(f,{n:secrets.randbits(51)for n in names+OTHER})
    names=read(f)
    with ThreadPoolExecutor(6)as pool:list(pool.map(fetch,names))
    missing=[n for n in names if not (P/"raw"/(n+".npz")).exists()]
    print("missing",missing)
    require(not missing,"incomplete")
    seal(D/"inventory.json",{n:sha(P/"raw"/(n+".npz"))for n in names})
if __name__=="__main__":prepare()
