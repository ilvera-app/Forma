"""Independent Strogatz inventory, without formula metadata."""
from .dimension_data import ROOT,P,D
from forma.paths import *
import urllib.request as url
import numpy as np,gzip,io
from concurrent.futures import ThreadPoolExecutor

def get(n):
    f=P/"extra"/(n+".npy")
    if f.exists():return
    for root in [ROOT,"https://media.githubusercontent.com/media/EpistasisLab/pmlb/master/"]:
        try:
            b=url.urlopen(root+"datasets/"+n+"/"+n+".tsv.gz",timeout=15).read()
            raw=gzip.decompress(b)
            columns=raw.splitlines()[0].split()
            j=columns.index(b"target")
            a=np.loadtxt(io.BytesIO(raw),skiprows=1)
            require(a.shape==(400,3)and np.isfinite(a).all(),"bad data")
            a=a[:,[i for i in range(3)if i!=j]+[j]]
            buf=io.BytesIO()
            np.save(buf,a)
            atomic(f,buf.getvalue())
            return
        except Exception:
            if root!=ROOT:raise
if __name__=="__main__":
    names=[s.split("\t")[0]for s in url.urlopen(ROOT+"pmlb/all_summary_stats.tsv").read().decode().splitlines()if s.startswith("strogatz_")]
    require(len(names)==14,"unexpected inventory")
    with ThreadPoolExecutor(5)as pool:list(pool.map(get,names))
    seal(D/"extra.json",{n:sha(P/"extra"/(n+".npy"))for n in names})
