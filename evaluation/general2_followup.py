"""Unscored development pass after inspecting two failures. No changes to V2."""
from .general2_read import *
from discovery.issue_analogy import attempt
def work(i):
    pkt=read(P/f"intake/{i}.json")
    if "test" not in pkt:return None
    r=read(P/"public.json")[i]
    answer=attempt(project(r),r["brief"],pkt)
    if answer["edit"]:print(i,answer["op"])
    return answer
if __name__=="__main__":
    with ProcessPoolExecutor(3)as pool:out=list(pool.map(work,range(read(D/"cases.json")["n"])))
    seal(P/"followup.json",out)
    seal(D/"followup-lock.json",dict(files=[sha(__file__),sha(HOME/"discovery/issue_analogy.py")],answers=key(out)))
