from pathlib import Path
import json
D=Path(__file__).parent
rows=json.loads((D/'timeline.json').read_text())
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Forma · What changed?</title><style>
body{background:#eff3ef;color:#143737;font:16px/1.48 system-ui;margin:auto;max-width:1080px;padding:4vw}small{color:#246254;letter-spacing:.12em}h1{font-size:clamp(28px,5vw,52px);letter-spacing:-.05em;margin:10px 0}p{max-width:80ch}section{margin:18px 0;background:white;padding:22px;border-radius:16px}article{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px}article div{padding:12px;background:#eef2f4;border-radius:9px}strong{display:block;font-size:23px}
button,select{font:inherit;border:1px solid #c1d0cf;border-radius:8px;background:white;color:#1b4642;padding:8px;margin:3px;max-width:95%}button{cursor:pointer}button:hover{background:#daf1e7}
input{width:100%;accent-color:teal}#pages div{padding:13px;font-size:14px}#pages b{display:block;margin-bottom:9px}#pages .new{background:#125b52;color:white}#pages .held{background:#ffebbe;color:#63470b}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#143737;color:white;padding:15px;border-radius:10px;font-size:13px}a{color:teal}h2{font-size:20px}
</style><main><small>FORMA / PROJECT MEMORY / 13 DECEMBER 2026</small><h1>What should Forma reopen?</h1>
<p>Explore 24 edits to a disposable Flaskr project. Each of five page previews was compared with a fresh render. The index used observed reads and a database change log to choose what needed another look.</p>
<article><div><strong>120 / 120</strong>page results matched</div><div><strong>58</strong>renders avoided</div><div><strong>12</strong>rechecked but unchanged</div><div><strong>50</strong>outputs changed</div></article>
<section><small>FOLLOW A CHANGE</small><h2>Start with steps 7 to 9</h2>
<p>A preferred template appears with the same content as the fallback. After a restart, editing the old fallback has no effect. Editing the preferred template now matters.</p>
<select id=choice aria-label="Change"></select><button id=prior>Previous</button><button id=next>Next</button><input id=slider aria-label="Step" type=range min=1 max=24 value=7>
<article id=pages></article>
<p id=groups></p><p id=time></p><h2>What triggered the checks?</h2><pre id=why></pre></section>
<section><small>TRADE-OFFS</small><h2>Local changes favored selective checks</h2><p>16 steps touched fewer than five previews. Selective refresh took 2.82 s versus 5.33 s rebuilding all pages. The eight wider steps took 4.30 s versus 2.72 s. Times exclude initial setup and the separate validation harness.</p>
<p>The monitor itself is a dependency. Turning off an update trigger exposed a stale publication. The revised tracker checks the database identity and trigger definitions before trusting a revision.</p></section>
<a href="README.md">Methods and limits</a> · <a href="stress.txt">Failure tests</a> · <a href="summary.txt">Measurements</a>
<script>
const data=DATA,el=id=>document.getElementById(id),pages={I:'Public index',A:'Edit 1',B:'Edit 2',F:'Edit 5',C:'Create'};
for(const r of data){const op=document.createElement('option');op.textContent=r.step+' · '+r.name;op.value=r.step;el('choice').append(op)}
function show(n){
 let r=data[n-1];el('choice').value=n;el('slider').value=n;el('prior').disabled=n===1;el('next').disabled=n===24;
 el('pages').replaceChildren();const lines=[];
 for(const [id,title] of Object.entries(pages)){
 const card=document.createElement('div'),heading=document.createElement('b');heading.textContent=title;
 card.className=r.changed.includes(id)?'new':r.dirty.includes(id)?'held':'reuse';
 card.append(heading,card.className==='new'?'Changed':card.className==='held'?'Rechecked, same':'Reused');
 el('pages').append(card);if(r.why[id])lines.push(title+' / '+r.why[id].join(' · '))}
 el('groups').textContent=r.groups.length?'Updated groups · '+r.groups.join(' · '):'No group output changed.';
 el('time').textContent=r.tests+' of '+r.all+' distinct dependencies probed · '+r.cost.toFixed(1)+' ms selective · '+r.full.toFixed(1)+' ms full';
 el('why').textContent=lines.join('\\n\\n')||'No recorded dependency changed value.'}
el('slider').oninput=()=>show(+el('slider').value);el('choice').onchange=()=>show(+el('choice').value);
el('prior').onclick=()=>show(+el('slider').value-1);el('next').onclick=()=>show(+el('slider').value+1);show(7)
</script></main></html>"""
(D/'report.html').write_text(html.replace('data=DATA','data='+json.dumps(rows).replace('<','\\u003c')),encoding='utf8')
