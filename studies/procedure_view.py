"""Offline explorer for a synthesized fixed-point program and learned branch readouts."""
from forma.paths import *
from forma import procedures as p
from .procedure_owner import OUT


def pretty(t):
    if t=="x":return "x"
    if t=="i":return "identity"
    if t[0]=="table":return f"decode({t[1]}, {pretty(t[3])}, {pretty(t[4])})"
    ops={"loop":"repeat","t":"transpose","not":"invert","call":"apply","mul":"compose"}
    return ops.get(t[0],t[0])+"("+", ".join(pretty(c) for c in t[1:])+")"


PAGE="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Forma · Inside a discovered procedure</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#192f34;font:16px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:auto;padding:38px 20px 60px}h1{font-size:clamp(34px,5vw,56px);line-height:1.04;letter-spacing:-.04em;margin:15px 0}
h2{font-size:22px;letter-spacing:-.025em;margin:0 0 10px}p{max-width:730px}
small{font:650 12px monospace;letter-spacing:.08em;text-transform:uppercase;color:#25665b}
button,select{font:inherit;border:1px solid #c8d1cd;padding:8px 14px;border-radius:10px;background:white;color:inherit;cursor:pointer}
button:hover{background:#e8f4ec}button.primary{background:#145e55;color:white}button:disabled{opacity:.55}
section{padding:22px;border-radius:18px;border:1px solid #d6dbd5;background:white;margin:20px 0}
.row{display:flex;align-items:center;gap:12px;flex-wrap:wrap;justify-content:space-between}
code{display:block;background:#153b39;color:#e3f9f1;border-radius:10px;padding:14px;overflow-wrap:anywhere}
#board{display:grid;grid-template-columns:repeat(9,1fr);gap:4px;max-width:405px;margin:12px auto}
#board>*{text-align:center;aspect-ratio:1;align-content:center;font-size:14px;padding:0;border:0;border-radius:5px}
#board button{background:#e5ebe8}#board .on{background:#145e55;color:white}#board .fresh{background:#f4c778}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:25px;align-items:center}
.note{font-size:14px;color:#516268}.bar{height:11px;background:#e8eeed;border-radius:8px;margin:8px 0 17px}
.bar i{display:block;height:100%;border-radius:8px;background:#278070}
@media(max-width:650px){.cols{grid-template-columns:1fr;gap:6px}section{padding:14px}}
</style>
<main><small>Forma / Program induction / 15 December 2026</small>
<h1>What did Forma invent?</h1>
<p>Forma received examples of pairs of graphs. It searched for a short executable rule, checked it on larger inputs and saved successful programs as reusable operations.</p>
<section><h2>One discovered loop</h2><code id="prog"></code>
<div class="cols"><div id="board"></div><div>
<small id="state"></small><h2 id="count"></h2>
<p>A green cell means its row can reach its column. Each pass joins paths through a middle node and keeps all previous connections. New links appear in gold.</p>
<p>Try a step or edit any cell to start a new graph. The loop ends when the next pass makes no change.</p>
<div class="row"><button id="step" class="primary">Run one step</button><button id="cycle">Add cycle</button><button id="reset">Reset</button></div>
</div></div><p class="note">This page executes the saved program on an eight-node example. The search language supplied composition, Boolean operations and repetition. Forma selected their combination.</p></section>
<section><div class="row"><h2>Can it combine procedures?</h2><select id="group" aria-label="Task group"><option value="all">All 96 tasks</option><option value="fork">Unequal branches</option><option value="nested">Two deep branches</option><option value="three">Three steps</option><option value="four">Four steps</option></select></div>
<p class="note">Every solve requires 60 exact answers on larger graphs. Each method may try up to 12,000 proposals.</p><div id="scores"></div>
<h2>A correction from task 15</h2><p>In a separate test, a new observation disproved a shortcut. Forma combined two derived relations and learned how to decode the result.</p>
<code id="repair"></code><p>The decoder numbered 6 keeps a pair when exactly one of the two branches contains it. This revision passed the 72 withheld cases and was recalled after restart.</p>
</section>
<p class="note">These experiments concern small directed relations. They do not measure unrestricted coding ability. <a href="README.md">Methods and failure cases</a></p>
</main><script>
const data=DATA,el=id=>document.getElementById(id);
let matrix,added,count;
el('prog').textContent=data.text;el('repair').textContent=data.repair;
const make=fn=>Array.from({length:64},(_,i)=>fn(i>>3,i%8));
function exec(t,a){
 if(t==='x')return a;
 if(t==='i')return make((i,j)=>i===j);
 const u=exec(t[1],a),v=exec(t[2],a);
 if(t[0]==='or')return u.map((x,i)=>x||v[i]);
 if(t[0]==='mul')return make((i,j)=>{for(let k=0;k<8;k++)if(u[8*i+k]&&v[8*k+j])return true;return false});
 throw Error("Unknown operation");
}
function draw(done=false){
 let html='<span></span>';
 for(let i=0;i<8;i++)html+='<span>'+i+'</span>';
 matrix.forEach((v,i)=>{if(i%8===0)html+='<span>'+Math.floor(i/8)+'</span>';html+='<button onclick="edit('+i+')" aria-label="Row '+Math.floor(i/8)+' column '+(i%8)+'" aria-pressed="'+v+'" class="'+(added[i]?'fresh':v?'on':'')+'">'+(v?'1':'')+'</button>'});
 el('board').innerHTML=html;el('count').textContent=matrix.filter(Boolean).length+' connections';
 el('state').textContent='Step '+count+(done?' · stable':' · '+added.filter(Boolean).length+' added');
 el('step').disabled=done;
}
function restart(){count=0;added=make(()=>false);draw()}
function edit(i){matrix[i]=!matrix[i];restart()}
el('step').onclick=()=>{const out=exec(data.code[1],matrix);added=out.map((x,i)=>x&&!matrix[i]);count++;matrix=out;draw(!added.some(Boolean))};
el('reset').onclick=()=>{matrix=make((i,j)=>j===i+1);restart()};
el('cycle').onclick=()=>{matrix[56]=true;restart()};
function scores(){
 const s=data.summary[el('group').value],names={scratch:'Scratch',always:'Learned library',chain:'Sequential only',compose:'Learned dimensions',rank:'Ranked dimensions'};
 el('scores').innerHTML=Object.keys(names).map(k=>{const t=s[k],n=t.solved+t.wrong+t.held;
 return '<div class="row"><b>'+names[k]+'</b><span>'+t.solved+'/'+n+' solved · '+t.wrong+' wrong · '+t.held+' held</span></div><div class="bar"><i style="width:'+100*t.solved/n+'%"></i></div>'}).join('')
}
el('group').onchange=scores;scores();el('reset').onclick();
</script></html>"""
if __name__=="__main__":
    code=read(OUT/"skills.json")["library"][0]
    require(code==["loop",["or","x",["mul","x","x"]]],"New program needs viewer update")
    data=dict(code=code,text=pretty(code),summary=read(OUT/"dimensions/summary.json"),
              repair=pretty(read(OUT/"challenge/15.json")["rows"]["active"]["program"]))
    atomic(OUT/"inspect.html",PAGE.replace("DATA",canonical(data).decode()).encode())
