"""Build a self-contained, offline summary. No network calls or dependencies at viewing time."""
from forma.paths import *
from html import escape
from datetime import datetime
import math
folder=HOME/"results/horizon"
evaluation=folder/"evaluation"


def load(tag):return read(evaluation/(tag+".json"))


def lineplot():
    metrics=read(folder/"training/five-hours/metrics.json")
    history=[dict(r,chosen=(r["step"]==metrics["best_step"]))for r in metrics["records"]]
    tests=load("supplement-trajectory")["records"]
    points=[p for p in history if p["chosen"]]
    assert len(points)==1
    x=lambda p:52+828*p["seconds"]/18001
    y=lambda v:250-270*v
    chosen=points[0]
    parts=['<svg role="img" aria-label="Held-out masked operation accuracy peaks early and falls through five hours" viewBox="0 0 912 294" xmlns="http://www.w3.org/2000/svg">']
    for tick in (.0,.2,.4,.6,.8):
        parts.append(f'<path d="M52 {y(tick)}H880" stroke="#dadfd7"/><text x="4" y="{y(tick)+4}">{tick*100:.0f}%</text>')
    for hour in range(6):
        parts.append(f'<text x="{52+hour*828/5}" y="279" text-anchor="middle">{hour}h</text>')
    parts.append(f'<path d="M{x(chosen)} 22 V250" stroke="#596561" stroke-dasharray="4 5"/><text x="{x(chosen)+9}" y="19">selected at 13 min</text>')
    for data,color,fn in [(tests,"#007367",lambda p:p["correct"]/p["sites"]),(tests,"#bf562a",lambda p:p["subset"]["top10"]/p["subset"]["n"])]:
        path=" ".join(f"{x(p):.1f},{y(fn(p)):.1f}" for p in data)
        parts.append(f'<polyline points="{path}" stroke="{color}" stroke-width="2.6" fill="none"/>')
        for p in data:
            parts.append(f'<circle cx="{x(p)}" cy="{y(fn(p))}" r="3" fill="{color}"><title>{p["seconds"]/60:.1f} minutes · {fn(p):.1%} · {p["step"]:,} updates</title></circle>')
    return "".join(parts)+"</svg>"


def panel(label,tip,v):
    return f'<article><small>{label}</small><strong>{v}</strong><p>{tip}</p></article>'


def outcome(title,rows):
    s=f'<section><h2>{title}</h2><div class="legend"><span>Passed</span><span>Wrong</span><span>Held or error</span></div>'
    for name,p,w,n in rows:
        s+=f'<div class="line"><b>{name}</b><div class="track"><i style="width:{100*p/n}%"></i><i style="width:{100*w/n}%"></i></div><code>{p} / {w} / {n-p-w}</code></div>'
    return s+"</section>"


def main():
    loc=load("ranking")["totals"]
    extra=load("supplement-stress")
    audit=load("supplement-ablation")
    assert load("projects")["stats"]["patches"]==0 and extra["totals"]["diagnosis/trained"]["survived"]==158
    tab=""
    for repo in sorted(loc,key=lambda k:-loc[k]["fusion"]["n"]):
        a,b=loc[repo]["fusion"],loc[repo]["lexical"]
        tab+=f'<tr><th>{escape(repo)}</th><td>{a["n"]}</td><td>{a["hit_1"]}</td><td>{a["hit_5"]}</td><td>{b["hit_5"]}</td><td>{a["all_5"]}</td></tr>'
    s="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Forma · Five hours of learning</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#16332d;background:#f6f7f1;font:16px/1.53 'Segoe UI',sans-serif}main{max-width:1080px;padding:4vw 4vw 60px;margin:auto}
header{border-top:5px solid #16332d;padding-top:13px;letter-spacing:1.9px;font-size:12px;font-weight:700}
h1{font:500 clamp(38px,6.1vw,68px)/1.07 Georgia;letter-spacing:-.03em;max-width:860px;margin:36px 0 15px}
h2{font-size:23px;margin:0 0 12px;line-height:1.25}h3{margin:19px 0 0}p{max-width:820px;margin:10px 0 16px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:29px 0}
article,section{background:white;border:1px solid #dfe4db;border-radius:12px;padding:24px;margin:15px 0}
article{margin:0;padding:19px}article p,.caption{font-size:14px;color:#425853;margin:6px 0}strong{font-size:37px;display:block;font-weight:620;letter-spacing:-.04em}
small{font-size:11px;letter-spacing:1.5px;font-weight:700;text-transform:uppercase}article:first-child{background:#123a33;color:white}article:first-child p{color:#dce7dc}
a{color:#006753}svg{width:100%;margin-top:10px}svg text{font:13px 'Segoe UI',sans-serif;fill:#53645d}
.line{display:grid;grid-template-columns:190px 1fr 146px;gap:12px;align-items:center;font-size:14px;margin:17px 0}code{font:14px Consolas,monospace;text-align:right}
.track{height:16px;display:flex;background:#dbe1da;border-radius:4px;overflow:hidden}.track i,.legend span:before{display:block;background:#007367}.track i+i,.legend span:nth-child(2):before{background:#bf562a}
.legend{display:flex;flex-wrap:wrap;gap:18px;font-size:13px}.legend span:before{content:'';display:inline-block;width:10px;height:10px;margin-right:6px;border-radius:2px}.legend span:nth-child(3):before{background:#dbe1da}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #e3e7df;padding:8px}th:first-child{text-align:left}
summary{cursor:pointer;font-weight:600;margin:14px 0}details{border-top:1px solid #dbe1da}nav{display:flex;gap:16px;flex-wrap:wrap;font-size:14px;margin:20px 0}
@media(max-width:680px){.grid{grid-template-columns:1fr}.line{grid-template-columns:1fr auto;gap:4px}.track{grid-row:2;grid-column:span 2}section{padding:16px}article{padding:14px}}
@media print{section,article{break-inside:avoid}*{print-color-adjust:exact}main{padding:0}nav{display:none}}
</style><main><header>FORMA &nbsp; / &nbsp; ENGINEERING EVALUATION &nbsp; · &nbsp; 16 DEC 2026</header>
<h1>Repair improved. Whole projects remain out of reach.</h1>
<p>Forma can search small edits and verify example behavior. The biggest failure happens earlier in an actual repository. It rarely turns an issue into a target it can check.</p>
<nav><a href="#training">Learning curve</a><a href="#coding">Coding tasks</a><a href="#field">Project trials</a><a href="README.md">Detailed report</a><a href="METHOD.md">Method</a></nav>
<div class="grid">"""
    s+=panel("Historical requests","No patch emitted. Three timed out. Upstream tests were unavailable.","0 / 84")
    s+=panel("Unmarked repairs","Survived extra checks after 172 initial passes. Faults were inserted into real routines.","158 / 192")
    s+=panel("Whole routines","29 more suggestions were wrong. The original engine passed 28 and made 13 wrong suggestions.","30 / 217")
    s+='''</div><section id="training"><h2>Five hours, 615,699 updates</h2>
<p>The frozen validation rule picked checkpoint 24,830. Continuing to train lowered held-out operation accuracy from 73.7% to 68.4%. The last checkpoint and the selected one each passed 172 unmarked repairs.</p>
<div class="legend"><span>Operation recovery · 29,337 sites</span><span>Top ten retrieval · fixed 2,048 queries</span></div>'''
    s+=lineplot()
    s+='''<p class="caption">After selection we replayed every checkpoint. The retrieval curve uses a fixed sample against the complete bank. Hover over points for details.</p></section>
<section><h2>Finding a routine among 20,278 candidates</h2><p>The joint index ranked the correct routine first 8,422 times. Word matching achieved 6,842 and the neural model alone achieved 5,038. The index scored 1,503 distinct entries per query on average.</p>
<details><summary>How much did adaptive expansion help?</summary><p>The first probe found 3,126 correct top choices. Expansion raised that to 8,422. Always using the widest indexed search reached 8,428. Over 92% of queries went to full width. Intermediate probes repeated work.</p></details></section><div id="coding"></div>'''
    for title,k,choices in [
        ("Editing a marked operation · 453 tasks","repair",[("Statistical prior","original"),("Fixed shortlist","fixed"),("Trained adaptive","trained"),("Wide search","wide"),("Cautious","cautious")]),
        ("Locating one or two faults · 192 tasks","diagnosis",[("Damaged input","unchanged"),("Statistical prior","prior"),("Trained adaptive","trained")]),
        ("Writing an entire routine · 217 tasks","creation",[("Original engine","original"),("Adaptive only","adaptive"),("Adaptive and trained","integrated")])]:
        v=load(k)["totals"]["all"]
        s+=outcome(title,[(name,v[tag]["pass"],v[tag]["wrong"],v[tag]["n"])for name,tag in choices])
    s+='''<p class="caption">Counts use the primary evaluation. Tasks overlap across tracks. Additional calls refuted 7 marked repairs, 13 unmarked repairs and 4 whole routines. One repair in each track had no further valid observation.</p>
<section><h2>How much time did narrower search save?</h2><p>Replaying 180 marked tasks took 116.6 seconds with adaptive search and 151.3 seconds with wide search. Every emitted answer matched its earlier run. The fixed shortlist took 110.1 seconds and solved fewer tasks in the full experiment.</p></section>
<section><h2>What happens when evidence disappears?</h2>'''
    for k,name in [("repair","Marked"),("diagnosis","Unmarked"),("creation","Whole routines")]:
        d=audit[k]["summary"]["short"]
        s+=f'<p><b>{name}</b> · Reducing the public examples changed passes from {d["base"].get("pass",0)} to {d["reduced"].get("pass",0)} across {d["paired"]["n"]} matched requests.</p>'
    s+='''<p class="caption">Supplemental replay with the same held-out checks. Only requests with changed inputs count.</p><details><summary>What if only one example is available?</summary><p>On 217 tasks the engine submitted 106 previews with a single supplied example. Only 20 passed broader checks. In contrast, explicit contradictions caused it to withhold on all 217 tasks in either order.</p></details></section>
<section><h2>Does the same evidence give the same answer?</h2><p>Reversing the public examples changed 20 of 217 whole-function proposals or submission decisions. Two passing functions became wrong. Four of 192 unmarked repair verdicts changed. The final public observation serves as a veto, so order affects which evidence is available during search.</p></section>
<section id="field"><h2>Actual issue reports · 12 repositories</h2><p>The combined ranking placed a changed file in the first five on 539 of 1,127 reports. All changed Python files appeared there on 400. A separate 84-request run attempted complete project work. Eighty needed evidence, one held and three timed out.</p>
<details open><summary>View repository breakdown</summary><div class="scroll"><table><thead><tr><th>Repository</th><th>Issues</th><th>First</th><th>Top five</th><th>Lexical top five</th><th>All in five</th></tr></thead><tbody>'''+tab+'''</tbody></table></div></details></section>
<section><h2>Why a checked preview can be wrong</h2><p>In 89 reconstructed package tasks, Forma proposed 11 patches. Three passed the extracted examples. Fresh checks refuted all three.</p>
<details open><summary>Inspect the counterexamples</summary>
<p><b>sqlparse</b> · The preview removed both ends of any string. It changed <code>plain</code> to <code>lai</code>.</p>
<p><b>Click</b> · The preview stripped whitespace and left an ANSI reset sequence intact.</p>
<p><b>chardet</b> · For an empty language code it delivered an empty string. The reference returns <code>None</code>.</p></details></section>
<section><h2>Where it works today</h2><p>On seven familiar demonstration projects, the preview command emitted two patches. The repaired billing functions and inventory counter each passed 512 extra calls. Adaptive search without the new weights achieved the same outcome.</p><nav><a href="../../build/horizon/preview-fv0gqbgl/result/proposal.patch">Billing patch</a><a href="../../build/horizon/preview-tpbns58d/result/proposal.patch">Inventory patch</a><a href="example-replay.json">Replay results</a></nav></section>
<h2>Decision</h2><p>Keep ranked repair as a research tool. Require stronger evidence before showing a patch. Prioritize turning real requests into reproducible failures and checking the resulting changes against independent project tests.</p>
<nav><a href="evaluation/comparison.json">Paired results</a><a href="evaluation/supplement-stress.json">Extra checks</a><a href="evaluation/supplement-releases.json">Counterexamples</a><a href="review-plan.json">Frozen protocol</a></nav></main></html>'''
    atomic(folder/"index.html",s.encode())


if __name__=="__main__":main()
