"""Generate the comparison directly from locked outcomes."""
from forma.paths import *
OUT=HOME/"results/retrieval"


def build():
    d=dict(scales=read(OUT/"scaling/summary.json"),replay=read(OUT/"scaling/replay.json")["stats"])
    for f in ("transfer","stdlib"):
        d[f]=dict(summary=read(OUT/f/"summary.json"),links=read(OUT/f/"comparisons.json"))
    page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Forma · Finding a procedure</title><style>
*{box-sizing:border-box}body{max-width:1070px;margin:auto;padding:36px 22px 80px;background:#f5f3ed;color:#173330;font:16px/1.55 system-ui}
header,.row{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
a{color:#235e53}small,th{font:600 12px/1.5 ui-monospace,monospace;text-transform:uppercase;letter-spacing:1px}
h1,h2{font:500 50px/1.07 Georgia;margin:30px 0 12px}h2{font-size:30px}
select{max-width:100%;padding:8px 12px;background:white;border-radius:8px;color:inherit;font:inherit;border:1px solid #97ada8}
.box{background:white;border:1px solid #d5dad3;border-radius:14px;padding:20px;overflow:auto;margin-top:18px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;white-space:nowrap}td,th{text-align:right;border-bottom:1px solid #dbe2da;padding:12px 9px}td:first-child,th:first-child{text-align:left}
tr.focus{background:#e2f5ee;font-weight:600}tr.base{background:#f7eee2}
p{max-width:86ch}input{width:100%;accent-color:#196552}label{color:#315b55}output{font-weight:bold}
.track{background:#f0ede6;border-radius:4px;height:12px;overflow:hidden}.track div{height:100%;background:#277b72}
#compare{display:grid;grid-template-columns:145px 1fr 106px;gap:11px;align-items:center;margin:15px 0}
</style><header><small>Forma / Procedure retrieval</small><a href="README.md">Study methods and limitations</a></header>
<h1>Finding a procedure in memory</h1>
<p>Explore two separate questions. Can a behavior index identify an executable procedure? Can links between real Python functions help recover a hidden call?</p>
<h2>01 · Executable behavior</h2>
<p>65,536 finite machines. The learner sees fresh sensor readings, then challenges a proposed match. Frozen memory has only the first 32,768 machines.</p>
<div class="box"><div class="row"><small>Task group</small><select id="group"><option value="available">All available</option><option value="initial">Original half</option><option value="update">Added half</option><option value="related">Near neighbors</option><option value="independent">Independent</option><option value="absent">Absent procedures</option></select></div>
<table><thead><tr><th>Method</th><th>Exact</th><th>Wrong</th><th>Held</th><th>Mean candidates</th><th>Index entries</th></tr></thead><tbody id="results"></tbody></table>
<p>Held means Forma returned no answer. For an absent procedure, withholding is the desired outcome. A full scan checks metadata for every entry. Only survivors require opening an executable table.</p></div>
<div class="box"><div class="row"><small>Build cost + repeated queries</small><label>Queries <output id="number"></output></label></div>
<input type="range" min="1" max="100000" value="1280" id="amount" aria-label="Projected number of queries"><div id="compare"></div>
<p>Seconds estimated from a shuffled replay on the same host. Includes one index build. Extrapolation assumes the same mix of queries and excludes file loading.</p></div>
<h2>02 · Missing calls in Python</h2>
<div class="box"><div class="row"><select id="corpus" aria-label="Corpus"><option value="transfer">17 packages · 22,571 definitions</option><option value="stdlib">Standard library · 29,501 definitions</option><option value="both">Both collections</option></select>
<select id="scope" aria-label="Relationship"><option value="all">All callers</option><option value="new">Unseen relationship</option><option value="known">Known relationship</option><option value="none">No visible peer</option></select></div>
<table><thead><tr><th>Method</th><th>Correct in top 5</th><th>Recall</th><th>Missed</th></tr></thead><tbody id="calls"></tbody></table>
<p>These are static source references. A candidate in the first five is a retrieval hit, not a verified program. Unseen relationships have at least one visible peer and no recorded direct or co-use link to the missing procedure.</p></div>
<script>
const data=DATA,el=s=>document.getElementById(s),fmt=x=>x.toLocaleString("en-US");
const names={learned:"Two learned routes",arbitrary:"Two fixed routes",frozen:"Frozen",scan:"Full scan",all:"All twelve routes",compact:"Compact + links",direct:"Direct links only",no_links:"No graph",full:"All postings",raw:"No learned ranking"};
const tr=(a,v)=>'<tr class="'+(["learned","compact"].includes(a)?"focus":a=="frozen"?"base":"")+'">'+[names[a],...v].map(x=>"<td>"+x+"</td>").join("")+"</tr>";
function draw(){
 let a=Number(el("amount").value),modes=["frozen","scan","arbitrary","learned","all"];
 el("number").textContent=fmt(a);
 el("results").innerHTML=modes.map(m=>{let v=data.scales[m][el("group").value];return tr(m,[(v.exact||0)+" / "+v.n,v.wrong||0,v.held||0,v.mean_touched.toFixed(2),m==="scan"?"packed mask":fmt(data.replay[m].postings)])}).join("");
 let times=modes.map(m=>{let v=data.replay[m];return v.build_s+a*v.query_s/v.examples});
 el("compare").innerHTML=times.map((v,i)=>'<span>'+names[modes[i]]+'</span><div class="track"><div style="width:'+100*v/Math.max(...times)+'%"></div></div><b>'+v.toFixed(2)+' s</b>').join("");
 let c=el("corpus").value,z=el("scope").value;
 el("calls").innerHTML=["frozen","raw","no_links","direct","compact","full"].map(m=>{
 let v=0,n=0;for(let s of c=="both"?["transfer","stdlib"]:[c]){let r=data[s].links[z][m];v+=r.correct;n+=r.n}
 return tr(m,[v+" / "+fmt(n),(100*v/n).toFixed(1)+"%",fmt(n-v)])}).join("");
}
for(let k of ["amount","group","scope","corpus"])el(k).oninput=draw;draw();
</script></html>"""
    atomic(OUT/"inspect.html",page.replace("DATA",canonical(d).decode()).encode("utf-8"))


if __name__=="__main__":build()
