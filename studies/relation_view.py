"""Offline viewer of already graded models. No learner imports this program."""
import json,zlib
from . import deliberation_owner as owner
from forma.paths import *

def extract(i):
    payload=json.loads(zlib.decompress((owner.OUT/f"{i:02}.z").read_bytes()))
    m=owner.device(i)
    reference=owner.parents(m)
    return dict(truth=list(zip(*m.transitions)),parents=[[sum(1<<j for j in range(8)
        if (a,j,o) in reference)for o in range(8)]for a in range(3)],
        models={arm:dict(n=len(k["observations"]),seen=[a*256+x for a,x,y in k["observations"]],
          masks=[f["parents"] for f in k["fields"]],output=[f["predictions"]for f in k["fields"]])
          for arm,k in payload.items()})

HTML="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Forma · How a dependency was learned</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f5f0;color:#192f34;font:16px/1.5 system-ui}main{max-width:980px;margin:auto;padding:5vw 24px}
h1{font-size:clamp(30px,5vw,52px);line-height:1.04;letter-spacing:-.045em;margin:15px 0}
small{font:600 12px monospace;letter-spacing:.1em;color:#14655d}
section{padding:20px;margin-top:18px;border:1px solid #d1d8d2;background:white;border-radius:16px}
.controls{display:flex;flex-wrap:wrap;gap:14px;align-items:end}select,button{font:inherit;background:white;border:1px solid #c0cdc9;border-radius:7px;padding:8px;cursor:pointer}
label{font-size:14px}select{display:block;color:inherit}button:hover{background:#dcece7}
.on{background:#0b655b;color:white}.on:hover{background:#22494a}.err{color:#a53624;background:#fce5d8}
.row{display:grid;grid-template-columns:repeat(8,1fr);gap:5px;text-align:center}
.row span{border-radius:8px;padding:8px 0;font:600 17px monospace}
svg{display:block;width:100%;height:auto}p{max-width:760px}h2{font-size:18px;margin:6px 0 12px}
#count{font-weight:600;color:#125a55}footer{margin-top:24px;color:#516267;font-size:14px}
</style><main><small>FORMA &nbsp; / &nbsp; 48 FROZEN SYSTEMS &nbsp; / &nbsp; DEC 2026</small>
<h1>What changes what?</h1>
<p>Choose a device and an action. Each line connects an input bit to a future effect. Toggle the input bits to compare Forma’s forecast with the measured system.</p>
<div class="controls"><label>Device<select id="device"></select></label>
<label>Knowledge<select id="arm"><option value="active">Adaptive</option><option value="early">First 96 queries</option><option value="passive">Random, same budget</option></select></label>
<label>Action<select id="action"><option>0</option><option>1</option><option>2</option></select></label>
<button id="miss">Show a missed effect</button></div>
<section><div id="count"></div><p id="seen"></p><h2>Inputs</h2><div class="row" id="inputs"></div>
<svg viewBox="0 0 800 158" id="lines" aria-label="Influence links"></svg>
<div class="row" id="names"></div><h2>Predicted response</h2><div class="row" id="pred"></div>
<h2>Reference response</h2><div class="row" id="actual"></div></section>
<p><b style="color:#096355">Green</b> links match the reference. <b style="color:#bb4124">Dashed red</b> links were missed. <b style="color:#8155ad">Violet</b> links were inferred incorrectly.</p>
<footer>These are resettable simulations with fully visible state. The reference is available to this viewer only after grading. An edge means that changing just that input can affect the output in at least one configuration. It may have no effect in the current one. Device IDs start at zero. <a href="README.md">Study notes</a></footer>
</main><script>
const data=DATA, el=id=>document.getElementById(id);
let x=0;
data.forEach((v,i)=>el('device').add(new Option(String(i).padStart(2,'0'),i)));
const list=fn=>Array.from({length:8},(_,j)=>fn(j)).join('');
function render(){
 const d=data[+el('device').value],m=d.models[el('arm').value],a=+el('action').value;
 const p=m.output[a][x],y=d.truth[a][x];
 let n=0;
 el('inputs').innerHTML=list(j=>'<button aria-label="Input '+j+'" aria-pressed="'+!!(x&1<<j)+'" class="'+(x&1<<j?'on':'')+'" onclick="toggle('+j+')">'+(x>>j&1)+'</button>');
 el('lines').innerHTML=list(j=>list(i=>{
 const yes=m.masks[a][i]>>j&1,real=d.parents[a][i]>>j&1;
 if(!yes&&!real)return '';
 if(yes!=real)n++;
 const u=50+100*j,v=50+100*i;
 return '<path d="M'+u+' 6 C'+u+' 92 '+v+' 66 '+v+' 152" fill="none" stroke="'+(real?yes?'#147064':'#b6371d':'#8155ad')+'" stroke-opacity="'+(yes==real?'.54':'1')+'" stroke-width="'+(yes==real?2:4)+'" '+(!yes?'stroke-dasharray="6 4"':'')+'><title>Input '+j+' to effect '+i+'</title></path>'
 }));
 el('names').innerHTML=list(j=>'<small>E'+j+'</small>');
 el('pred').innerHTML=list(j=>'<span class="'+((p^y)>>j&1?'err':'')+'">'+(p>>j&1)+'</span>');
 el('actual').innerHTML=list(j=>'<span>'+(y>>j&1)+'</span>');
 const hits=m.output[a].filter((v,j)=>v===d.truth[a][j]).length;
 el('count').textContent=m.n+' queries across all actions · '+hits+'/256 exact responses for this action · '+n+' link errors';
 el('seen').textContent='Configuration '+x+' · '+(m.seen.includes(256*a+x)?'measured during learning':'unseen during learning')+' · '+(p==y?'correct forecast':'forecast contradicted');
}
function toggle(j){x^=1<<j;render()}
el('miss').onclick=()=>{el('device').value='24';el('arm').value='active';el('action').value='0';x=96;render()};
for(const id of ['device','arm','action'])el(id).onchange=render;
render();
</script></html>"""
if __name__=="__main__":
    raw=HTML.replace("DATA",canonical([extract(i) for i in range(48)]).decode()).encode()
    atomic(owner.OUT.parent/"inspect.html",raw)
