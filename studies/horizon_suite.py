"""Execute a frozen evaluation without passing the grader's replies to any predictor."""
from .horizon_assess import *
from .horizon_trials import WORKERS
from .horizon_locations import PARTS
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone


def now():return datetime.now(timezone.utc).isoformat()


def batch(command):
    log=STORE/"logs"
    log.mkdir(exist_ok=True,parents=True)
    file=log/(command.replace(" ","-")+".log")
    start=time.perf_counter()
    with file.open("ab")as handle:
        handle.write((now()+" "+command+"\n").encode())
        handle.flush()
        run=subprocess.run([sys.executable,"-B","-u","-m","studies.horizon_"+command.split()[0],*command.split()[1:]],
                    stdout=handle,stderr=subprocess.STDOUT)
    end=dict(command=command,finished=now(),code=run.returncode,seconds=time.perf_counter()-start)
    print(canonical(end).decode(),flush=True)
    return end


def main():
    if not (RESULT/"lock.json").exists():lock()
    ready()
    env={k:"1"for k in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS")}
    os.environ.update(env,PYTHONUTF8="1",PYTHONHASHSEED="13045")
    started=now()
    groups={f"trials {k}":WORKERS for k in ("creation","repair","diagnosis")}
    groups["field"]=PARTS
    groups["packages"]=WORKERS
    future={}
    finished=[]
    with ThreadPoolExecutor(max_workers=7)as pool:
        def add(cmd):
            future[pool.submit(batch,cmd)]=cmd
        for i in range(WORKERS):add(f"trials creation {i}")
        add("locations predict")
        add("assess semantic")
        add("catalog")
        for i in range(WORKERS):
            if i<PARTS:add(f"field {i}")
            add(f"trials repair {i}")
        add("controls")
        for i in range(WORKERS):
            add(f"trials diagnosis {i}")
            add(f"packages {i}")
        for f in as_completed(future):
            finished.append(f.result())
            atomic(STORE/"suite-progress.json",canonical(dict(start=started,completed=finished,expected=len(future))))
        # All workers are closed before opening the reference code for scoring.
        grades=[]
        for stem in groups:
            assert len([r for r in finished if r["command"].startswith(stem+" ")])==groups[stem]
            if all(r["code"]==0 for r in finished if r["command"].startswith(stem+" ")):
                grades.append(pool.submit(batch,stem+" grade"))
        for f in as_completed(grades):finished.append(f.result())
        if (RESULT/"projects-lock.json").exists()and(RESULT/"ranking-lock.json").exists():
            finished.append(batch("locations grade"))
    summary=dict(start=started,end=now(),jobs=finished,errors=[r["command"]for r in finished if r["code"]!=0])
    seal(RESULT/"suite.json",summary)
    print(summary["errors"],flush=True)


if __name__=="__main__":main()
