"""Learn plausible sizes and partitions from solved memory programs, never grader labels."""
import json,zlib,random
from collections import Counter
from forma import intuition as it,dynamics as d
from forma.paths import *
from .train_intuition import fit,OUT

def main():
    x,y,used=[],[],[]
    for sub in ("","confirmation","reciprocal"):
        folder=HOME/"results/signal"/sub
        for idx,h in sorted(read(folder/"lock.json")["archives"].items()):
            path=folder/f"{int(idx):02}.z"
            require(sha(path)==h,"Changed evidence")
            data=json.loads(zlib.decompress(path.read_bytes()))
            k=(data.get("pair") or data["signal"])["packet"]
            if not k["model"] or k["conflicts"]:continue
            if k.get("pair"):
                which=k["pair"]["cuts"]
                shape=k["pair"]["shapes"]
            elif k.get("program"):
                which=[v["cut"]for v in k["program"]]
                shape=[v["shape"]for v in k["program"]]
            else:continue
            labels={tuple(c):f"{s[0]}-{s[1]}" for c,s in zip(which,shape)}
            m=d.Dynamics.restore(k["model"])
            require(all(m.forecast(t)==v for t,v in k["records"]),"Contradicted theory")
            reader=d.Instrument(3,lambda x:None,"training",121)
            reader.responses={tuple(t):v for t,v in k["records"]}
            cuts,rows=it.describe(reader)
            for c,r in zip(cuts,rows):
                y.append(labels.get(c,"omit"))
                x.append(r)
            used.append(h)
    for shuffle in (False,True):
        if shuffle:random.Random(572879).shuffle(y)
        model,_=fit(x,y)
        result=dict(model=model,teachers=used,counts=dict(Counter(y)),script=sha(__file__))
        print(len(used),seal(OUT/("shape_shuffle.json" if shuffle else "shape.json"),result))

if __name__=="__main__":main()
