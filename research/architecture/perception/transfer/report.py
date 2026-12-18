from pathlib import Path
import json,html
D=Path(__file__).resolve().parent
def read(name):return json.loads((D/name).read_text())
cases=read('role-tests.json')
assert len(cases)==96
assert all(bool(x['inferred_rows'])==bool(x['native_ids']) for x in cases)
assert all((x['blind_matches']==1)!=bool(x['native_ids']) for x in cases)
roles=read('mapping.json')
names=['Acting user','Object type','Object number','Request comment','Saved text']
rows=''.join('<tr><th>'+names[k]+'</th><td>'+ '<br>'.join(html.escape(' → '.join(map(str,p))) for p in paths)+'</td></tr>' for k,paths in zip(roles['positions'],roles['decoded']))
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Forma · Native receipt transfer</title><style>
body{background:#edf1f0;color:#163737;font:16px/1.5 system-ui;max-width:970px;margin:auto;padding:4vw}section{background:white;border-radius:14px;padding:22px;margin-top:16px;overflow:auto}h1{font-size:clamp(28px,4vw,47px);line-height:1.13}h2{margin:0 0 12px}th,td{text-align:left;padding:9px;border-bottom:1px solid #dfe6e5}table{border-collapse:collapse;width:100%}button{font:inherit;border:1px solid teal;color:#14514b;background:white;border-radius:6px;padding:7px;cursor:pointer}button[aria-pressed=true]{background:#135c50;color:white}b,a{color:#145c57}code{overflow-wrap:anywhere}small{letter-spacing:.08em}footer{margin-top:20px}</style>
<small>FORMA / CHAPTER 2 / 13 DECEMBER 2026</small>
<h1>Can Forma recognize a save in a different project?</h1>
<p><b>Unchanged system stopped at its Flask pin.</b> A new generic matcher learned field correspondences from six controlled writes in Django-reversion. The driver supplied the write operation and the five relevant inputs.</p>
<section><h2>Which record belongs to the request?</h2>
<p>Choose a test. All values occur on the first record, but two play the wrong roles.</p>
<button id=n>Swapped numbers</button> <button id=t>Swapped text</button>
<p><label><input id=extra type=checkbox> Include the genuine save as well</label></p>
<table><thead><tr><th>Observation</th><th>User</th><th>Object</th><th>Comment</th><th>Text</th></tr></thead><tbody id=grid></tbody></table>
<p id=decision></p><p>These are replays of the first batch. Nothing is written to a database from this page.</p></section>
<section><h2>Why the harder cases mattered</h2><table><tr><th>Method</th><th>Original checks correct</th><th>Role swaps correct</th></tr>
<tr><td>Exactly one linked record containing all values</td><td>168 / 168</td><td>0 / 96</td></tr>
<tr><td>Discovered field mapping</td><td>168 / 168</td><td>96 / 96</td></tr></table>
<p>Original set includes 36 unique matching histories and 132 cases to withhold. The role tests were designed after seeing the tie. Their error rates cannot be generalized to ordinary use.</p></section>
<section><h2>What it found</h2><table>"""+rows+"""</table><p>Field names were decoded for this report. The observer used hashed paths, supplied SQLite relationships and exact value equality.</p></section>
<section><h2>Where it breaks</h2>One unrelated sixth input made every match impossible. The history also looked identical when a retry never occurred. A matching record cannot certify the physical attempt.</section>
<footer><a href="README.md">Methods and scope</a> · <a href="scores.txt">Scores</a> · <a href="role-tests.json">Role probes</a> · <a href="history.json">History</a></footer>
<script>
const samples=DATA, el=id=>document.getElementById(id);
let numeric=true;
function draw(){
 const [first,second]=numeric?samples.slice(0,2):samples.slice(2,4);
 const [user,tag,text,type,obj]=first.query;
 const right=[user,obj,tag,text],wrong=numeric?[obj,user,tag,text]:[user,obj,text,tag];
 const both=el('extra').checked;
 el('grid').replaceChildren();
 for(const entry of [['Request',...right],['Swapped',...wrong],...(both?[['Genuine',...right]]:[])]){
 let tr=document.createElement('tr');for(const v of entry){let cell=document.createElement('td');cell.textContent=v;tr.append(cell)}el('grid').append(tr)}
 const e=both?second:first;
 el('decision').textContent='Value-only matches '+e.blind_matches+'. Role-aware matches '+e.inferred_rows.length+'. Native API matches '+e.native_ids.length+'.';
 el('n').setAttribute('aria-pressed',numeric);el('t').setAttribute('aria-pressed',!numeric);
}
el('n').onclick=()=>{numeric=true;draw()};el('t').onclick=()=>{numeric=false;draw()};el('extra').onchange=draw;draw();
</script></html>"""
(D/'report.html').write_text(page.replace('DATA',json.dumps(cases[:4])),encoding='utf8')
