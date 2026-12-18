from evaluation.experience_transfer import *
from discovery.consolidate import initialize,seed_from,consolidate
R=D/"consolidation"
G=P/"consolidation"
def design():
    path=R/"protocol.json"
    files=[sha(q)for q in [__file__,HOME/"discovery/consolidate.py",P/"2400.pt",D/"protocol.json"]]
    if not path.exists():
        seal(path,dict(files=files,systems=[[name,secrets.randbits(51)+(1<<59)]for name in WORLDS for _ in range(4)],
            sizes=[32,128,512],durations=[3,4,5,6],horizons=[1,12],queries=128,
            goal="Same 320 steps from neural fast weights vs standalone, with snapshots at 32 and 128. No forgetting claim."))
    s=read(path)
    require(s["files"]==files,"version")
    return s
def trial(p):
    torch.set_num_threads(2)
    raw=trainset(p)
    tests={str(t):tensors([q for q,_ in samples(p,t)])for t in p["horizons"]}
    output={}
    rule=model()
    for n in p["sizes"]:
        episodes=[tuple(v[:,:n//4]for v in group)for group in raw]
        rows={}
        @torch.no_grad()
        def save(tag,fn):
            rows[tag]={t:((fn(x,a)>0).long()@(1<<torch.arange(6))).tolist()for t,(x,a)in tests.items()}
        w=initialize(rule,episodes)
        save("fast",lambda x,a:evolve(w,x,a))
        for mode in ("scratch","warm"):
            torch.manual_seed(13008)
            net=seed_from(w,6,4)
            if mode=="scratch":
                with torch.no_grad():
                    net.mix.w.normal_(0,.03)
                    net.mix.b.zero_()
                    net.memory.fill_(.75)
            consolidate(net,episodes,320,lambda j,m:save(mode+str(j),m),8954)
        output[n]=rows
        print(n,flush=True)
    seal(R/"lock.json",dict(version=key(p),answers=seal(G/"answers.json",output)))
def grade(p):
    require(read(R/"lock.json")==dict(version=key(p),answers=sha(G/"answers.json")),"lock")
    answers=read(G/"answers.json")
    out={}
    for t in p["horizons"]:
        y=np.stack([label for _,label in samples(p,t)])
        actual=(y>0).astype(int)@(1<<np.arange(6))
        n=p["queries"]
        changed=actual[:,:n]!=actual[:,n:]
        out[t]={}
        for size,arms in answers.items():
            row={}
            for arm,pred in arms.items():
                hit=actual==np.array(pred[str(t)])
                both=hit[:,:n]&hit[:,n:]
                row[arm]=dict(exact=float(hit.mean()),paired=float(both[changed].mean()),by_world=dict(zip(WORLDS,hit.mean(1).reshape(-1,4).mean(1).tolist())),systems=hit.mean(1).tolist())
            out[t][size]=row
            print(t,size,{k:round(v["exact"],4)for k,v in row.items()})
    seal(R/"scores.json",out)
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="run":trial(p)
    grade(p)
