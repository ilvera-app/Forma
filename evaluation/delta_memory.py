"""Audit previously eligible decisions on reload and on the next live checkpoints."""
from discovery.consequence_fit import *
from evaluation.delta_human import load,setup,protocol,ARMS,H,F,R
from forma.paths import *
def main():
    data,hold=episodes()
    prior=set()
    prior_hold=set()
    log=[]
    for tag in [0,1,2,3,4,"stream0","stream1"]:
        if type(tag)==int:
            rec=read(D/"stable.json")[tag]
            file=P/f"stable-{tag}.npz"
            require(sha(file)==rec["sha"],"checkpoint")
            k=rec["episodes"]
        else:
            file=F/f"{tag}.npz"
            require(sha(file)==read(R/f"lock{tag[-1]}.json")["sha"],"stream")
            k=len(data)
        m=Space.restore(file)
        wins=set(np.flatnonzero(assess(m,data[:k])))
        second=set(np.flatnonzero(assess(m,hold)))
        gaps=m.constraints@(m.w@UTILITY)-m.bound
        require(np.all(gaps>=-1e-7),"violated memory")
        log.append(dict(step=tag,seen=m.n,protected=m.count,inequalities=len(gaps),
            observed_wins=len(wins),lost=len(prior-wins),hold=len(second),lost_hold=len(prior_hold-second)))
        prior=wins
        prior_hold=second
    print(log[-3:])
    seal(D/"memory.json",log)
if __name__=="__main__":main()
