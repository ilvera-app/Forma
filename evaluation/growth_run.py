"""Prediction receives only the parent files, public failure and old controls."""
from discovery.growth_repairs import *
from evaluation.growth_source import D,P
from forma.paths import read,seal,sha,HOME,STATE
import warnings,sys,zlib,json
from concurrent.futures import ProcessPoolExecutor
LIMIT=72
ARMS=["scratch","frozen","updated"]
def design():
    hashes=[sha(p)for p in [__file__,HOME/"discovery/growth_repairs.py",HOME/"evaluation/growth_score.py",
       HOME/"discovery/consequence_space.py",HOME/"discovery/delta_rules.py",D/"public.json",
       STATE/"delta-v1/stable-4.npz",STATE/"delta-v1/repairs/stream1.npz"]]
    seal(D/"protocol.json",dict(files=hashes,arms=ARMS,limit=LIMIT,criterion="All eligible historical regressions. Independent maintainer check or two novel differential repairs and two preserved controls. Report separately."))
    return read(D/"public.json")
def work(task):
    warnings.simplefilter("ignore")
    i,h=task
    f=P/"public"/f"{i}.bin"
    require(sha(f)==h,"input")
    out=P/"proposals"/f"{i}.json"
    if out.exists():return sha(out)
    packet=json.loads(zlib.decompress(f.read_bytes()))
    data=catalogue(packet)
    memo={}
    rec={}
    for arm,net in zip(ARMS,[Protected(),Protected.restore(STATE/"delta-v1/stable-4.npz"),Protected.restore(STATE/"delta-v1/repairs/stream1.npz")]):
        ids=rank(data,net,LIMIT)
        rec[arm]=search(packet,data,ids,memo)
    print(i,len(data[0]),[int(bool(a["edit"]))for a in rec.values()],flush=True)
    return seal(out,dict(results=rec,n=len(data[0]),public=h))
if __name__=="__main__":
    p=design()
    with ProcessPoolExecutor(4)as pool:hashes=list(pool.map(work,zip(p["jobs"],p["digests"],strict=True)))
    seal(D/"lock.json",dict(protocol=sha(D/"protocol.json"),outputs=hashes))
