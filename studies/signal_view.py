"""Post-score explorer. The learner never reads this file or the reference tables."""
import json,zlib
from . import signal_owner as owner
from .signal_audit import compile_program
from forma.paths import *

def extract(i):
    out=owner.OUT
    proof=read(out/"audit.json")["receipts"][str(i)]
    data=json.loads(zlib.decompress((out/f"{i:02}.z").read_bytes()))["signal"]["packet"]
    model,states=compile_program(data["program"])
    env=owner.device(i)
    signal=data["program"][1]["signal"]
    require(proof["contrast"],"Missing measured pair")
    return dict(id=i,proof=proof,model=model.pack(),env=env.pack(),
         flags=[signal[x] for x,y in states],consumer=[y for x,y in states],measured=[x for x,y in data["records"]],
         spent=data["steps"],queries=data["added"],miss=model.difference(env))

HTML="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Forma | A hidden switch</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f3ec;color:#162d35;font:16px/1.5 system-ui}
main{max-width:980px;margin:auto;padding:36px 22px 70px}
header,.controls,.panel{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
small,.eyebrow{font:650 12px monospace;letter-spacing:.08em;text-transform:uppercase;color:#29685c}
h1{font-size:clamp(34px,5.3vw,54px);line-height:1.04;letter-spacing:-.05em;margin:28px 0 12px}
h2{font-size:22px;letter-spacing:-.03em}p{max-width:740px}select,button{font:inherit;font-weight:550;color:inherit;background:white;border:1px solid #bec9c6;border-radius:10px;padding:10px 15px;cursor:pointer}
button:hover{border-color:#1b6257;background:#eff7f4}button.primary{color:white;background:#13594c;border-color:#13594c}
button:disabled{opacity:.55;cursor:default}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:22px 0}
.card{background:white;border:1px solid #d5dad6;padding:20px;border-radius:18px;min-width:0}
.path{display:flex;align-items:center;gap:5px;flex-wrap:wrap;min-height:60px;margin:8px 0}
.step{font:600 16px monospace;padding:7px 10px;background:#edf0f3;border-radius:6px}
.new{background:#d2ede6;color:#124c40}
.tile{padding:10px 0;border-top:1px solid #e8ebea;display:flex;align-items:center;justify-content:space-between;gap:6px}
.tile b{font:650 24px monospace}.tile.hero b{font-size:44px}
.flag{border-radius:8px;padding:3px 11px;background:#f8edd3;color:#7a5111}.flag.hot{background:#dbebe9;color:#17574b}
.info{background:#e2eee8;border-radius:12px;padding:14px 18px;margin:20px 0}.error{color:#982f11;background:#ffeddf}
.note{font-size:14px;color:#516167}footer{margin-top:32px;border-top:1px solid #c9d2cc;padding-top:18px}
@media(max-width:580px){.grid{gap:7px}.card{padding:12px}.tile{flex-wrap:wrap;font-size:13px}.tile.hero b{font-size:32px}.step{padding:4px 6px}.path{min-height:80px}}
</style>
<main><header><span class="eyebrow">Forma / private memory study</span><label>Device <select id="device"></select></label></header>
<h1>Same display. Different futures.</h1>
<p id="intro"></p>
<div class="grid" id="cards"></div>
<div class="controls"><div id="actions"></div><button id="restart">Restore histories</button></div>
<div class="info" id="result" aria-live="polite"></div>
<section class="card"><small>Exhaustive review</small><h2 id="quality"></h2><p id="review"></p><button id="show">Inspect a hidden error</button></section>
<footer class="note">Each row comes from the saved model and the separate reference simulator. Button presses after the initial histories run entirely in this page. The inferred bit can have its labels reversed. A match with the physical switch means agreement after a single consistent choice of polarity across every reachable history. The model was never supplied that switch. <a href="README.md">Study notes</a></footer>
</main><script>
const data=DATA, el=id=>document.getElementById(id);
let path=[],single=false;
for(const d of data)el("device").add(new Option(String(d.id),d.id-60));
function render(){
 const d=data[+el('device').value],proof=d.proof,c=proof.contrast;
 const bases=single?[[],[]]:[c.left,c.right];
 const outputs=[];
 el('intro').textContent=single?'Both panels replay the shortest known disagreement on this device. Restore the histories to compare the original observations.':'The two histories below ended on display '+c.display+'. Forma inferred a different memory bit for each. Try action '+c.action+' on both to test the prediction.';
 el('cards').innerHTML=bases.map((base,i)=>{
   const seq=base.concat(path);
   const q=seq.reduce((v,a)=>d.model.successors[v][a],0),r=seq.reduce((v,a)=>d.env.successors[v][a],0);
   const expected=d.model.outputs[q],y=d.env.outputs[r];
   const measured=d.measured.some(t=>t.join()==seq.join());
   outputs.push([expected,y]);
   const line=(name,value,cls='')=>'<div class="tile '+cls+'"><span>'+name+'</span><b>'+value+'</b></div>';
   return '<div class="card"><small>History '+(i?'B':'A')+'</small><div class="path">'+seq.map((a,j)=>'<span class="step '+(j>=base.length?'new':'')+'">'+a+'</span>').join('›')+'</div>'+
     line('Actual display',y,'hero')+line('Predicted',expected,expected==y?'':'error')+
     line('Inferred bit','<span class="flag '+(d.flags[q]?'hot':'')+'">'+d.flags[q]+'</span>')+
     line('Second memory state',d.consumer[q])+'<p class="note">'+(measured?'Measured during acquisition':'Unseen during acquisition')+'</p></div>'
 }).join('');
 const wrong=outputs.some(t=>t[0]!=t[1]);
 el('result').className=wrong?'info error':'info';
 el('result').textContent=wrong?'Forecast contradicted. The stored model and reference disagree.':
 !path.length?'Both displays and second memory states agree. Only the inferred bit crossing between memories differs in the inputs to the second update.':
 'Both predictions match. The reference displays are '+outputs[0][1]+' and '+outputs[1][1]+'.';
 el('actions').innerHTML=[0,1,2].map(a=>'<button class="'+(a==c.action&&!path.length?'primary':'')+'" onclick="advance('+a+')">Action '+a+'</button>').join(' ');
 el('quality').textContent=proof.exact?'Every reachable future matches':'Some futures differ';
 el('review').textContent=d.queries+' measured sequences · '+d.spent+' total button presses. '+(proof.physical_match?'The inferred bit matches the private switch across all histories.':'The inferred bit does not consistently match the private switch.')+' Across all 20 devices, 19 bits matched and 16 complete models were exact.';
}
function advance(a){path.push(a);render()}
function reset(){path=[];single=false;render()}
el('device').onchange=el('restart').onclick=reset;
el('show').onclick=()=>{const j=data.findIndex(d=>d.miss!==null);el('device').value=String(j);path=data[j].miss.slice();single=true;render()};
render();
</script></html>"""
if __name__=="__main__":
    raw=HTML.replace("DATA",canonical([extract(i) for i in range(60,80)]).decode()).encode()
    atomic(owner.OUT/"inspect.html",raw)
