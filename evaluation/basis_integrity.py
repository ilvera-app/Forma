"""Check study hashes, seed independence and actual action changes on every fresh V1 panel."""
from forma.paths import *

D=HOME/"results/basis-stream"
G=STATE/"basis-stream"

def run():
    report={}
    seeds=set()
    for arm in ("coordinate-v1/release","basis-stream/general","basis-stream/lifetime/general",
                "basis-stream/autonomous/general"):
        d=HOME/"results"/arm
        s=read(d/"protocol.json")
        f=STATE/arm/"answers.json"
        lock=read(d/"lock.json")
        require(lock["version"]==key(s) and lock["answers"]==sha(f),"prediction lock "+arm)
        answers=read(f)
        panel=[k for k in s["jobs"]if k.startswith("fresh")]
        values=[seed for k in panel for w,seed in s["jobs"][k]]
        require(len(values)==len(set(values)) and seeds.isdisjoint(values),"seed collision")
        seeds.update(values)
        stat=dict(fresh=len(values),panels=len(panel),lock=sha(d/"lock.json"))
        if arm.startswith("basis-stream"):
            method="deployed" if arm.endswith("autonomous/general")else "guarded"
            stat.update(changed=sum(int(i!=j)for k in panel for i,j in zip(
                answers[k]["previous"],answers[k][method],strict=True)))
        report[arm]=stat
    report["unique_fresh_seeds"]=len(seeds)
    report["studies"]={}
    for arm in ("autonomous/check","graph/check","metric/check","metric/audit","twins","teacher",
             "lifetime/check","lifetime/comparison","adaptive-transfer","transfer"):
        f=G/arm/"answers.json"
        lock=read(D/arm/"lock.json")
        require(lock["version"]==key(read(D/arm/"protocol.json")) and lock["answers"]==sha(f),
                "prediction lock "+arm)
        report["studies"][arm]=sha(D/arm/"scores.json")
    print({k:v for k,v in report.items()if k!="studies"})
    seal(D/"integrity.json",report)
if __name__=="__main__":run()
