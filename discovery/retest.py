"""Second study with new devices. Reuse grader and protocol checks unchanged."""
from . import core_trial as trial
from .core_trial import *

def fingerprint():
    return {s:sha(HOME/"discovery"/(s+".py"))for s in ["reason","device","core_trial","retest","revision"]}

trial.OUT=OUT/"revision"
trial.CACHE=CACHE/"revision"
trial.MODES=["full","balanced","scratch","frozen","revised"]
trial.sources=fingerprint
def run(j):
    from .device import task
    p=trial.freeze()
    with subprocess.Popen([sys.executable,"-B","-u","-m","discovery.retest","worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as child:
        for i in range(j,len(p["seeds"]),6):
            for style in STYLES:
                file=trial.CACHE/style/f"{i:03}.json"
                if file.exists():continue
                past,pool,g,opt,m,h,k,w=task(p["seeds"][i],style)
                rng=int(key(["probe",i])[:8],16)
                send(child.stdin,[past,pool,g,rng])
                calls={mode:[]for mode in trial.MODES}
                while True:
                    message=json.loads(child.stdout.readline())
                    if isinstance(message,dict):break
                    mode,a,x=message
                    require(x in pool and 0<=a<6 and len(calls[mode])<max(BUDGET),"invalid request")
                    y=int(m[a,x])
                    calls[mode].append([a,x,y])
                    send(child.stdin,y)
                require(all(len(l)==max(BUDGET)for l in calls.values()),"budget")
                seal(file,dict(calls=calls,reply=message,inputs=key([past,pool,g]),protocol=sha(trial.OUT/"protocol.json")))
        child.stdin.close()
        require(child.wait()==0,"worker error")

if __name__=="__main__":
    if sys.argv[1]=="worker":
        from . import reason
        from .revision import revised
        old=reason.reason
        def dispatch(prior,pool,ask,goals,mode,budgets,seed):
            if mode=="revised":return revised(prior,pool,ask,goals,budgets,seed)
            return old(prior,pool,ask,goals,mode,budgets,seed)
        reason.reason=dispatch
        trial.worker()
    elif sys.argv[1]=="grade":trial.grade()
    else:
        trial.freeze()
        with ProcessPoolExecutor(6)as pool:list(pool.map(run,range(6)))
        trial.grade()
