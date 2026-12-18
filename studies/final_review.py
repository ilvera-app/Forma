"""Last read-only check on supplemental results, report links and frozen scoring."""
from studies.verify_horizon import verify
from studies.horizon_assess import *
from html.parser import HTMLParser
import re


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.ids=set()

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if "id"in attrs:self.ids.add(attrs["id"])
        if "href"in attrs:self.links.append(attrs["href"])


def final_check():
    verify()
    extra=read(OUT/"reliability.json")
    require(extra["weights"]==sha(WEIGHTS)and extra["source"]==sha(HOME/"studies/withhold_review.py"),"Wrong reliability policy")
    require(read(OUT/"reliability-checks.json")["source"]==sha(OUT/"reliability.json"),"Reliability data mismatch")
    require(read(OUT/"reliability-checks.json")["protocol"]==sha(HOME/"studies/reliability_grade.py"),"Reliability grader changed")
    n=0
    for i,h in extra["stamps"].items():
        require(sha(STORE/"boundaries"/f"{int(i):04}.json")==h,"Boundary changed")
        n+=1
    order=read(OUT/"order-lock.json")
    require(order["source"]==sha(HOME/"studies/order_review.py")and order["weights"]==sha(WEIGHTS),"Order study changed")
    require(read(OUT/"order.json")["log"]==sha(OUT/"order-lock.json"),"Reversal records changed")
    for k,data in order["log"].items():
        for i,h in data.items():
            require(sha(STORE/"reversal"/k/f"{int(i):04}.json")==h,"Reversal changed")
            n+=1
    demos=read(OUT/"examples.json")
    replay=read(OUT/"example-replay.json")
    require(demos["source"]==sha(HOME/"studies/preview_review.py")and replay["source"]==sha(HOME/"studies/preview_execution.py"),"Demos changed")
    for v in demos["records"]:
        if not v.get("patch"):continue
        f=HOME/v["folder"]/"result/proposal.patch"
        require(f.read_text()==v["patch"]and any(r["patch"]==key(v["patch"])and r["after"]==512 for r in replay["results"]),"Preview mismatch")
    html=Links()
    html.feed((OUT/"index.html").read_text(encoding="utf-8"))
    html.close()
    targets=html.links[:]
    for p in OUT.glob("*.md"):
        targets+=re.findall(r"\]\(([^)]+)\)",p.read_text(encoding="utf-8"))
    local=[p for p in targets if not p.startswith("http")]
    for item in local:
        require(item[1:]in html.ids if item.startswith("#")else (OUT/item).is_file(),"Broken "+item)
    print("supplemental packets",n,"local references",len(local),"demo records",len(demos["records"]))
    print("policy",sha(WEIGHTS),"protocol",sha(OUT/"review-plan.json"))


if __name__=="__main__":final_check()
