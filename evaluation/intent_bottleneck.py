"""Scorer-side diagnostic only. The policy never receives true effects during V1."""
from evaluation.intent_field_general import *
@torch.inference_mode()
def run():
    torch.set_num_threads(3)
    s=design()
    require(read(D/"general-lock.json")==dict(protocol=key(s),answers=sha(P/"general.json")),"lock")
    ms=models()
    checks=read(P/"general.json")
    out={}
    for tag,jobs0 in s["jobs"].items():
        rows=[case(*j)for j in jobs0]
        x,z,r,q,actual,truth=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*(a+b for a,b in rows))]
        for name in ("metric","field"):
            m=ms[name]
            prediction=torch.cat([m.predict(a,b,b,c)for a,b,c in zip(x.split(32),z.split(32),q.split(32))])
            value=torch.cat([m.predict(a,b,b,c)for a,b,c in zip(z.split(32),r.split(32),actual.split(32))])
            choice=value.sigmoid().prod(2).argmax(1)
            correct=truth[torch.arange(len(choice)),choice].bool().all(1)
            errors=(prediction>0)!=(actual>0)
            out[tag+"_"+name]=dict(with_real_effects=int(correct.sum()),all_effect_bits_correct=float((~errors.any(2)).float().mean()),
                 bit_accuracy=float((~errors).float().mean()),fixed=sum(int(truth[i,j].all())for i,(j,_)in enumerate(checks[tag][name+"_composed"])))
    print(out)
    seal(D/"bottleneck.json",dict(files=sha(__file__),diagnostic=out))
if __name__=="__main__":run()
