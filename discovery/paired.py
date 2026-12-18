"""Match self-generated and human English for the very same intents."""
from .reversal import *
def main():
    tables,rows=source("test")
    out={}
    for arm in ("human","verified"):
        r=read(BANK/(arm+"-self.json"))
        other=read(BANK/(arm+"-answers.json"))["answers"]
        z=defaultdict(list)
        for i,p in zip(r["ids"],r["answers"],strict=True):
            z[i].append(signature(rows[i]["sql"])==signature(p))
        c=Counter()
        for i,correct in z.items():
            if len(correct)!=3:continue
            human=signature(rows[i]["sql"])==signature(other[i])
            c["intents"]+=1
            c["human"]+=int(human)
            c["generated"]+=sum(correct)
            c["all_three"]+=int(all(correct))
            c["perfect_but_missed_human"]+=int(all(correct)and not human)
            c["human_only"]+=int(human and not any(correct))
        out[arm]=c
    print(out)
    seal(FOLDER/"paired.json",out)
if __name__=="__main__":main()
