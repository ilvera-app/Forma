"""Offline dashboard from locked results. No reference implementation is sent to a solver."""
from .intuition_owner import ROOT
from forma.paths import read,canonical,atomic

PAGE="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Forma • Reasoning and intuition</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#192f34;font:16px/1.5 system-ui,sans-serif}
main{max-width:1070px;margin:auto;padding:45px 22px 65px}h1{font-size:clamp(34px,5.4vw,60px);letter-spacing:-.05em;line-height:1.04;margin:12px 0}
h2{font-size:24px;letter-spacing:-.025em;margin:4px 0 12px}p{max-width:780px}
small,.tag{font:bold 12px monospace;letter-spacing:.08em;text-transform:uppercase;color:#25665b}
button,select{font:inherit;border:1px solid #c8d1cd;padding:9px 14px;border-radius:20px;background:white;color:inherit;cursor:pointer}
button[aria-pressed=true]{background:#145e55;color:white;border-color:#145e55}
.panel{padding:22px;border-radius:18px;border:1px solid #d6dbd5;background:white;margin:18px 0}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.grid>div{background:#e5efea;border-radius:13px;padding:15px}
b.stat{display:block;font-size:clamp(24px,4vw,42px);letter-spacing:-.045em;font-variant-numeric:tabular-nums}
.row{display:flex;align-items:center;gap:12px;flex-wrap:wrap;justify-content:space-between}
nav{display:flex;gap:6px;flex-wrap:wrap;margin-top:30px}
.bar{height:12px;border-radius:7px;background:#dfe5e5;margin:6px 0 18px;overflow:hidden}.bar i{display:block;height:100%;background:#687b85;border-radius:7px}.bar i.fast{background:#148573}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;white-space:nowrap}td,th{padding:10px;text-align:right;border-bottom:1px solid #dae1de}td:first-child,th:first-child{text-align:left}
th{font-size:13px;color:#516268}.scroll{overflow:auto}.note{font-size:14px;color:#556769}.bad{color:#a03928}
#detail{background:#f4f4ef;border-radius:12px;padding:14px}input{width:100%;accent-color:#147267}
@media(max-width:600px){.grid{grid-template-columns:1fr}.grid>div{display:flex;align-items:center;justify-content:space-between}.panel{padding:15px}}
</style>
<main><small>Forma / December 2026 / Controlled studies</small><h1>Can reasoning become intuition?</h1>
<p>Inspect where Forma saves computation and where a shortcut costs a correct answer. Each comparison names its baseline. The devices are small synthetic environments.</p>
<nav id="tabs"></nav>
<section class="panel"><div class="row"><h2 id="heading"></h2><select aria-label="Comparison" id="arm"></select></div>
<div class="grid" id="stats"></div><p id="message"></p>
<div id="bars"></div><div class="scroll"><table><thead><tr><th>Solver</th><th>Solved</th><th>Wrong</th><th>Held</th><th>Exact worlds</th><th>Time</th></tr></thead><tbody id="results"></tbody></table></div>
<p class="note">Time is the sum of worker elapsed times. A world is exact if every reachable future matches. Each device has four requests and 128 additional forecast tests.</p>
<div class="row"><label for="item">Inspect a device</label><select id="item"></select></div><p id="detail"></p></section>
<section class="panel"><small>Familiar devices / 94 consistent learned models</small><h2>When does compilation pay off?</h2>
<p>Move the slider to vary the number of new requests per model. The display estimates planning cost from the measured averages. Compilation is paid once.</p>
<div class="row"><label for="volume">Requests per model</label><b id="num"></b></div>
<input type="range" min="1" max="128" value="64" id="volume"><div id="planning"></div>
<p class="note">The original planner, forward breadth-first search, and compiled planner agreed on 6,016 decisions. All shared 99 wrong proposals. Timings exclude loading, history writes, and external verification.</p></section>
<p class="note">No-loss means no previously successful request, forecast or exact world was lost and no new wrong offer appeared. Matching the teacher can preserve its errors. <a href="README.md">Methods and limits</a></p>
</main><script>
const data=DATA,el=id=>document.getElementById(id);
let active=0;
const names={teacher:'Earlier hybrid',pruned:'Fixed pruning',proof:'Proof only',guard:'Guarded student',student:'Student',rank:'Student + ranking',shuffle:'Shuffled labels',general:'General only',checked:'Checked pruning',pair:'Full joint search',dual_rank:'Short learned search',memory:'Recall + rejection',edit:'Local repair'};
const bar=(label,value,max,unit,fast)=>'<div class="row"><span>'+label+'</span><b>'+value.toFixed(2)+' '+unit+'</b></div><div class="bar"><i class="'+(fast?'fast':'')+'" style="width:'+100*value/max+'%"></i></div>';
const stat=(x,label)=>'<div><small>'+label+'</small><b class="stat">'+x+'</b></div>';
function choose(i){
 active=i;const s=data.sets[i];
 el('tabs').innerHTML=data.sets.map((d,j)=>'<button aria-pressed="'+(j==i)+'" onclick="choose('+j+')">'+d.tab+'</button>').join('');
 el('heading').textContent=s.title;
 el('arm').innerHTML=Object.keys(s.summary).filter(a=>a!=s.ref).map(a=>'<option value="'+a+'">'+names[a]+'</option>').join('');
 el('arm').value=s.arm;
 el('item').innerHTML=s.rows.map((r,j)=>'<option value="'+j+'">'+String(j).padStart(2,'0')+' · '+r.group.replaceAll('_',' ')+'</option>').join('');
 el('item').value='0';render();
}
function render(){
 const s=data.sets[active],a=el('arm').value,n=s.rows.length,t=s.summary[s.ref],v=s.summary[a],audit=s.audit[a];
 const ok=!audit.lost_goals&&!audit.new_wrong&&!audit.lost_exact&&!audit.lost_forecasts;
 el('stats').innerHTML=stat((t.wall/v.wall).toFixed(2)+'×','Speed ratio')+stat(v.passed+' / '+4*n,'Solved')+stat(audit.lost_forecasts,'Forecasts lost');
 el('message').innerHTML='<b class="'+(ok?'':'bad')+'">'+(ok?'No measured losses.':'Quality changed.')+'</b> '+audit.lost_goals+' previously solved requests lost, '+audit.new_wrong+' new wrong offers, '+audit.lost_exact+' exact worlds lost. '+s.note;
 const max=Math.max(t.wall,v.wall)/1e9;
 el('bars').innerHTML=bar(names[s.ref],t.wall/1e9,max,'s',false)+bar(names[a],v.wall/1e9,max,'s',true);
 el('results').innerHTML=[s.ref,a].map(key=>{const r=s.summary[key];return '<tr><td>'+names[key]+'</td><td>'+r.passed+'</td><td>'+r.wrong+'</td><td>'+r.held+'</td><td>'+r.exact+'/'+n+'</td><td>'+(r.wall/1e9).toFixed(2)+' s</td></tr>'}).join('');
 const r=s.rows[+el('item').value].rows;
 el('detail').textContent=[s.ref,a].map(k=>names[k]+' · '+r[k].passed+'/4 solved · '+r[k].wrong+' wrong · '+r[k].hits+'/128 forecasts · '+(r[k].wall/1e6).toFixed(1)+' ms').join('   /   ');
}
function cost(){
 const n=+el('volume').value,w=data.warm;el('num').textContent=n;
 const totals=['original','bfs','compiled'].map(k=>(w.timing[k]*n/w.requests+(k=='compiled'?w.compile/w.models:0))/1e6);
 el('planning').innerHTML=totals.map((v,i)=>bar(['Original','Forward search','Compiled + setup'][i],v,Math.max(...totals),'ms',i==2)).join('');
}
el('item').onchange=el('arm').onchange=render;el('volume').oninput=cost;choose(0);cost();
</script></html>"""

def main():
    sets=[]
    for path,tab,title,arm,note in (
        ("confirmation/mixed","New worlds","First encounter · 72 devices","guard","The proof-only control was equally fast."),
        ("mixed","First student","Initial test · 96 devices","student","This first student could bypass reasoning without a certificate."),
        ("confirmation/mutual","Reciprocal","Two hidden signals · 32 devices","checked","The shorter learned solver is a quality trade-off."),
        ("revision/mixed","Changed rules","Memory transfer · 64 devices","edit","48 systems reuse earlier mechanisms. Only 16 are entirely new.")):
        folder=ROOT/path
        summary=read(folder/"summary.json")["all"]
        audit=read(folder/"audit.json")
        rows=read(folder/"scores.json")
        for r in rows:
            r["rows"]={k:{field:v[field] for field in ("passed","wrong","wall","hits")}for k,v in r["rows"].items()}
        sets.append(dict(tab=tab,title=title,arm=arm,note=note,ref=audit["reference"],rows=rows,
                         summary=summary,audit=audit["checks"]))
    data=dict(sets=sets,warm=read(ROOT/"warm/summary.json"))
    atomic(ROOT/"inspect.html",PAGE.replace("DATA",canonical(data).decode()).encode())

if __name__=="__main__":main()
