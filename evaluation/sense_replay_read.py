"""Frozen inference, all source revisions run inside the restricted guest."""
from evaluation.general2_sources import *
from discovery.active_report import probe as infer
import zlib,warnings
from concurrent.futures import ProcessPoolExecutor
def project(row):
    file=P/"parents"/(pin(row["repo"])+"-"+row["base"]+".bin")
    require(sha(file)==row["digest"],"parent")
    return json.loads(zlib.decompress(file.read_bytes()))
def packet(i):
    f=P/"sense-intake"/f"{i}.json"
    warnings.simplefilter("ignore")
    row=read(P/"public.json")[i]
    if not f.exists():
        try:report=infer(project(row),row["brief"])
        except Exception as e:report=dict(stats=dict(plans=0,ran=False,candidates=0,error=type(e).__name__))
        seal(f,report)
    return sha(f)
if __name__=="__main__":
    meta=read(D/"cases.json")
    require(key(read(P/"public.json"))==meta["public"],"changed")
    seal(D/"sense-reader.json",dict(files=[sha(__file__),sha(HOME/"discovery/active_report.py")],cases=key(meta)))
    with ProcessPoolExecutor(4)as pool:outputs=list(pool.map(packet,range(meta["n"])))
    seal(D/"sense-intake.json",outputs)
    print("sealed",len(outputs))
