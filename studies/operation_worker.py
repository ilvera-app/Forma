from forma.operations import Retriever
from forma.paths import *
import sys


def run():
    data=json.loads(input())
    agent=Retriever(data["index"])
    for line in sys.stdin:
        d=json.loads(line)
        try:
            result=agent.solve(d["job"],d["visible"],d["arm"])
        except Exception as e:
            result=dict(reason="pipeline error",error=type(e).__name__+" "+str(e)[:140],code=None)
        print(canonical(result).decode(),flush=True)


if __name__=="__main__":run()
