"""Learner sees action histories and observations only."""
import sys,json
from forma.procedure_portfolio import Portfolio
from forma.contrast_retention import Guarded
from forma.paths import canonical


def send(data):print(canonical(data).decode(),flush=True)


def ask(x):
    send(dict(query=x))
    return int(input())


if __name__=="__main__":
    mode=input().strip()
    agent=Portfolio('learned') if mode=='unguarded' else Guarded(mode)
    send(dict(ready=True))
    for line in sys.stdin:
        if line.strip()=="save":
            send(dict(rows=agent.rows,programs=list(agent.programs.items()),weights=agent.pred.w.tolist()))
            break
        seed,limit=json.loads(line)
        send(dict(result=agent.answer(ask,seed,actions=limit)))
