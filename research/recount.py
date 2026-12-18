"""Read existing files only. Run with Python 3 from any directory."""
from pathlib import Path
from collections import Counter
import json
root = Path(__file__).resolve().parent.parent

def rows(path):
    with (root/path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]

libs = sorted((root/"e2e/out").glob("*/summary.json"))
scores = [json.loads(p.read_text(encoding="utf-8")) for p in libs]
print(len(libs), "libraries")
print({k:sum(s[k] for s in scores) for k in ("functions","exact","typed","proven","gate_pass")})
pairs = Counter()
for p in libs:
    graph = json.loads(p.with_name("graph.json").read_text(encoding="utf-8"))
    for v in graph.values():
        if v["kind"] == "fn":
            pairs[(v.get("proof") or {}).get("verdict") == "PROVEN", bool((v.get("gate") or {}).get("passed"))] += 1
print("(proof, gate)",pairs)
w = rows("fork_az/guided/proj4/out/wish4.jsonl")
runs = [x for x in w if "skipped" not in x and "fail" not in x]
hits = [x for x in runs if x["target_before"]>0]
print("selected, ran, hit, rule, search",len(w),len(runs),len(hits),sum(x["reached_rule"] for x in hits),sum(x["reached"] for x in hits))
for name in sorted({x["wish"] for x in hits}):
    group = [x for x in hits if x["wish"]==name]
    print(name,len(group),sum(x["reached_rule"] for x in group),sum(x["reached"] for x in group))
d = "fork_az/guided/judge1/out/"
early = {x["cid"]:x for x in rows(d+"judge_dev3.jsonl")}
later = rows(d+"oracle_dev3.jsonl")
print("DEV follow-up", Counter((early[x["cid"]]["verdict"],x["truth"]) for x in later))
print("CT22",early["CT22"]["verdict"],next(x["witness"] for x in later if x["cid"]=="CT22"))
