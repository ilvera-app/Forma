from pathlib import Path
import json
D=Path(__file__).parent
events=[]
for n,(a,init,entries) in enumerate(json.loads((D/'traces.json').read_text())):
    for t,op,page,key,after,writer,early in entries:
        old=init[str(writer)]
        new=after[str(writer)]
        options=sorted(int(i) for i,v in init.items() if v==old)
        assert bool(key)==(len(options)>1 and old!=new)
        events.append([n,t,a,old,new,key,options,init,after])
        init=after
assert len(events)==640 and sum(bool(v[5]) for v in events)==170
template="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Forma · Continuity</title><style>
body{margin:0;background:#f1f4f4;color:#122d36;font:16px/1.5 system-ui}main{max-width:900px;margin:4vh auto;padding:0 5%}h1{font-size:clamp(25px,4vw,42px);line-height:1.1;margin:10px 0}b,small{color:#14645c}section{background:white;border-radius:14px;padding:18px;margin:15px 0}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:6px;border-bottom:1px solid #dfe6e6;font-variant-numeric:tabular-nums}button{font:inherit;border:1px solid #197866;color:#14645c;background:white;padding:6px 10px;border-radius:8px;cursor:pointer}input{width:100%;accent-color:#14645c}#grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(104px,1fr));gap:6px}#grid div{background:#eef2f4;padding:10px;border-radius:7px}#grid .maybe{background:#fff0c9}#grid .hit{background:#b9edda}p{margin:9px 0}small{letter-spacing:.06em}details{margin-bottom:36px}
</style><main><small>FORMA / CHAPTER 2 / FLASKR</small><h1>When does identity need a closer look?</h1>
<p>16 sessions · 12 known posts per session · 40 saves each. Every method starts with the same snapshot and sees every public page.</p>
<section><table><tr><th>Detail capture</th><th>Extra IDs</th><th>Resolved row states</th></tr>
<tr><td>Never</td><td>0</td><td>4,062 / 7,680</td></tr>
<tr><td>Random, 50 runs</td><td>170</td><td>5,372 average</td></tr>
<tr><td>Any duplicate</td><td>423</td><td>7,680</td></tr>
<tr><td><b>Only on a split</b></td><td><b>170</b></td><td><b>7,680</b></td></tr>
<tr><td>Always</td><td>640</td><td>7,680</td></tr></table></section>
<section><small id=label></small><input id=slider aria-label="Save number" type=range min=1 max=640 value=170>
<button id=back>Previous</button> <button id=next>Next</button> <button id=split>Next split</button>
<h2 id=heading></h2><p id=why></p><div id=grid></div>
<p>Each card shows a row's title and body before the save. Gold marks another possible source. Green marks the observed change. The replay includes grading data.</p></section>
<details open><summary>What still breaks</summary><p>Giving the tracker the wrong plausible ID at a split silently reversed two assignments. A missing ID left two rows unresolved. A detected gap suspended tracking until a fresh snapshot.</p><p>The policy is hand-written. These counts measure extra row IDs. Every save still requires observation and the database checks the old value. The study measures neither total storage nor execution speed.</p></details>
</main><script>
const events=DATA, el=id=>document.getElementById(id), slider=el('slider');
function draw(i){
 i=(i+640)%640; slider.value=i+1;
 let [n,t,a,x,y,k,opts,old,after]=events[i],same=x.join()==y.join();
 el('label').textContent='SAVE '+(i+1)+' / 640   ·   SESSION '+(n+1)+'   ·   STEP '+t;
 el('heading').textContent=same?'No visible change':k?'Ask for the row ID':'One possible source';
 el('why').textContent=same?'All visible values stayed the same. The identity of the writer is unknown.':('('+x.join(', ')+') changed to ('+y.join(', ')+'). '+(k?opts.length+' rows shared that value. SQLite returned row '+k+'.':'Only row '+opts[0]+' had that value.'));
 el('grid').replaceChildren();
 for(let [j,v] of Object.entries(old)){let d=document.createElement('div');d.className=same?'':after[j].join()!=v.join()?'hit':opts.includes(+j)?'maybe':'';d.textContent='Row '+j+' · '+v.join(' / ');el('grid').append(d)}
}
slider.oninput=()=>draw(+slider.value-1);el('back').onclick=()=>draw(+slider.value-2);el('next').onclick=()=>draw(+slider.value);el('split').onclick=()=>{let i=+slider.value%640;while(!events[i][5])i=(i+1)%640;draw(i)};draw(169);
</script></html>"""
(D/'replay.html').write_text(template.replace('DATA',json.dumps(events,separators=(',',':'))),encoding='utf8')
