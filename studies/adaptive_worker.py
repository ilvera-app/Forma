"""Receives public requirements and observations only."""
import sys,json,time
from forma.adaptive import Adaptive,SAFE
from forma.paths import canonical


def run():
    model=Adaptive()
    for line in sys.stdin:
        d=json.loads(line)
        try:
            result=model.solve(d["brief"],d["visible"],d["arm"])
        except SAFE+(RuntimeError,SyntaxError,OSError)as e:
            result=dict(reason="pipeline error",error=type(e).__name__+" "+str(e)[:140],code=None)
        print(canonical(result).decode(),flush=True)


if __name__=="__main__":run()
