"""Build a local-only, dependency-free evidence viewer from sealed ledgers."""
from forma.paths import *
D=HOME/"results/joint-v1/human"
P=STATE/"joint-v1/human"
rows=read(D/"scores.json")["rows"]
checks=read(D/"contracts.json")["rows"]
public=read(P/"public.json")
data=[]
for i,(r,c)in enumerate(zip(rows,checks,strict=True)):
    rec=read(P/f"proposals/{i}.json")
    require(r["i"]==c["i"]==rec["index"],"order")
    task=public[r["i"]]
    state="Verified"if c["joint"]else "Audit rejected"if r["joint"]["strict"]else "Insufficient evidence"if r["joint"]["complete"]else "Failed replay"if r["joint"]["proposed"]else "No visible failure"if not r["public_fail"]and r["available"]else "Unavailable"if not r["available"]else "No patch"
    out=rec["answers"]["joint"]
    data.append(dict(id=r["i"],name=task["entry_point"],state=state,scratch=c["scratch"],general=c["general"],
                     frozen=c["frozen"],online=c["joint"],trace=out["trace"],picked=out["chosen"]))
page="""<!doctype html><meta charset=utf-8><title>Forma • Coding evidence</title><meta name=viewport content="width=device-width, initial-scale=1">
<style>
body{margin:4vh auto;max-width:1060px;padding:0 20px;background:#101b24;color:#edf6fb;font:16px/1.5 system-ui}
small{color:#aac9dc;letter-spacing:1px}h1{font-size:clamp(30px,5vw,54px);letter-spacing:-.05em;line-height:1.04;margin:16px 0}
strong{color:#83eec0}article{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0}article div,section{background:#1b303f;border-radius:12px;padding:16px}
article div{flex:1;min-width:145px}b{font-size:32px;display:block}button,select{padding:10px 12px;border:1px solid #476478;background:#1a303d;color:white;border-radius:6px;margin:4px;font-size:16px;max-width:100%}
button{cursor:pointer}p{max-width:880px;color:#c7dce8}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{text-align:left;padding:8px;border-bottom:1px solid #395162}td:first-child{width:15%}section{margin:12px 0}h2{font-size:20px;overflow-wrap:anywhere}#body{max-height:400px;overflow:auto}footer{margin:22px 0;color:#9eb9cb}a{color:#8bd5ff}
</style>
<small>FORMA &nbsp; / &nbsp; LEARNING AND TRANSFER &nbsp; / &nbsp; PYTHON</small>
<h1>Which repairs held up?</h1>
<p>164 HumanEvalPack programs. Each solver could inspect up to 40 proposed programs using public examples. One patch per task was submitted before private tests were opened.</p>
<article><div><b>73</b>Proposals</div><div><b>48</b>Full checks passed</div><div><b>42</b>New failure fixed</div><div><b><strong>41</strong></b>After contract audit</div></article>
<p>The strongest control solved 42 by starting each program from the general checkpoint. The persistent model solved 41. The difference is inconclusive.</p>
<select id=filter><option>All tasks</option><option>Verified</option><option>Failed replay</option><option>Audit rejected</option><option>Wins over scratch</option><option>Losses to scratch</option><option>No patch</option><option>Insufficient evidence</option><option>Unavailable</option><option>No visible failure</option></select>
<select id=case></select><button id=next>Next →</button>
<section><h2 id=title></h2><p id=stats></p><div id=body></div></section>
<footer>Action numbers identify candidate edits within each program. Restored and lost refer to visible test indices. A visible pass can still fail hidden checks. The first example is a two-edit repair. This is a local adapted evaluation, not an official leaderboard result.</footer>
<script>
const data=DATA, el=id=>document.getElementById(id), filter=el('filter'), pick=el('case');
function show(){
const r=data[+pick.value];if(!r)return;
el('title').textContent=r.name+' · '+r.state;
el('stats').textContent=['scratch','general','frozen','online'].map(k=>k+' '+(r[k]?'✓':'×')).join('   /   ')+' · '+r.trace.length+' probes';
el('body').innerHTML=r.trace.length?'<table><thead><tr><th>Probe</th><th>Actions</th><th>Restored</th><th>Lost</th></tr></thead><tbody>'+r.trace.map((t,i)=>'<tr><td>'+(i+1)+'</td><td>'+(t.verified?'<strong>':'')+t.actions.join(' + ')+(t.verified?' ✓</strong>':'')+'</td><td>'+(t.fixed.join(', ')||'—')+'</td><td>'+(t.lost.join(', ')||'—')+'</td></tr>').join('')+'</tbody></table>':'No probes recorded.';
el('body').scrollTop=0}
function load(){pick.replaceChildren();data.forEach((r,i)=>{
const f=filter.value;if(filter.selectedIndex===0||f===r.state||filter.selectedIndex===4&&r.online>r.scratch||filter.selectedIndex===5&&r.online<r.scratch)pick.add(new Option('#'+r.id+' · '+r.name,i))});show()}
filter.onchange=load;pick.onchange=show;el('next').onclick=()=>{pick.selectedIndex=(pick.selectedIndex+1)%pick.length;show()};load();pick.value=data.findIndex(r=>r.picked.length===2&&r.online);show()
</script>"""
atomic(D.parent/"coding.html",page.replace("=DATA,","="+canonical(data).decode().replace("<","\\u003c")+",").encode())
