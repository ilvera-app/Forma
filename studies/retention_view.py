"""Build the offline comparison from sealed per-task scores, never typed report totals."""
from forma.paths import *
from . import retention_owner as relations,trace_owner as trace,compile_owner as confirmation,portfolio_owner as pressure,limits_owner as limits,contrast_owner as contrast


def generate():
    data=[]
    for o,title in [(relations,"Mathematical rules"),(trace,"First cursor test"),(confirmation,"Recombined actions"),
                    (pressure,"Three procedure slots"),(limits,"New data and smaller budgets"),(contrast,"Challenging shortcuts")]:
        proof=read(o.OUT/"paired.json")
        require(proof["scores"]==sha(o.OUT/"scores.json"),"Changed results")
        rows=read(o.OUT/"scores.json")
        warm=read(o.OUT/"before.json").get("warmup",0)
        data.append(dict(title=title,warm=warm,arms=o.ARMS,groups=o.GROUPS,
            rows=[[r["group"],r["trial"],[[v["status"][0],round(v["wall"]/1e6,4),
                    v.get("probes",v.get("queries")),v["route"]]for v in [r["rows"][a]for a in o.ARMS]]]for r in rows]))
    page="""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Forma · What experience changes</title><style>
*{box-sizing:border-box}body{max-width:1060px;margin:auto;padding:36px 22px 60px;background:#f4f3ed;color:#17302f;font:16px/1.5 system-ui}
header,.flex{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
a{color:#235e53}small,th{font:600 12px/1.5 ui-monospace,monospace;text-transform:uppercase;letter-spacing:1px}
h1,h2{font:500 50px/1.05 Georgia;margin:29px 0 12px}h2{font-size:27px}
select{max-width:100%;display:block;padding:9px 14px;background:white;border-radius:8px;color:inherit;font:inherit;border:1px solid #97ada8}
.controls{margin:24px 0}.box{background:white;border:1px solid #d5dad3;border-radius:14px;padding:20px;overflow:auto}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;white-space:nowrap}td,th{text-align:right;border-bottom:1px solid #dbe2da;padding:12px 9px}td:first-child,th:first-child{text-align:left}
tr.focus{background:#e2f5ee;font-weight:600}tr.base{background:#f7eee2}
#caption{margin:20px 0 0;color:#315b55}p{max-width:81ch}.legend{font-size:14px}i{display:inline-block;width:11px;height:11px;border-radius:100%;margin-right:5px}.series{width:100%;min-width:500px;display:block}
footer{margin-top:24px;color:#4b5c5b;font-size:14px}
</style><header><small>Forma / Retention study</small><a href="README.md">Methods and limits</a></header>
<h1>What experience changes</h1>
<p>Compare a learner that keeps updating with one whose memory stays fixed. Every answer is checked on all possible finite action sequences in its test environment.</p>
<div class="flex controls"><label><small>Study</small><select id="study"></select></label>
<label><small>Condition</small><select id="group"></select></label>
<label><input type="checkbox" id="warm"> Include warm-up</label></div>
<div class="box"><table><thead><tr><th>Memory</th><th>Exact</th><th>Wrong</th><th>Held</th><th>Sum, sec</th><th>Probes</th></tr></thead><tbody id="results"></tbody></table>
<p id="caption"></p></div><h2>As each history progresses</h2>
<div class="box"><div class="flex"><div class="legend"><i style="background:#bb703c"></i>Frozen &nbsp; <i style="background:#157967"></i>Learning</div>
<select id="metric" aria-label="Plot metric"><option value="ms">Mean time (ms)</option><option value="exact">Exact answers (%)</option><option value="probes">Probes per task</option><option value="reuse">Direct reuse (%)</option></select></div>
<svg viewBox="0 0 850 254" id="plot" class="series" role="img" aria-label="History progression"></svg>
<small>Task numbers within each history</small></div>
<footer>Timing sums per-task wall time, including observations and memory updates. Histories ran in parallel. Earlier studies use different procedures and tasks. Compare rows within a study. Direct reuse counts previously stored tables and specialized programs. For mathematical rules, probes count extra observations only. An exact score here makes no claim about arbitrary code.</footer>
<script>
const data=DATA,el=s=>document.getElementById(s),names={unguarded:"Without contrast checks",frozen:"Frozen",learned:"Learning",fifo:"First in, first out",lru:"Least recently used",lfu:"Least frequently used",all:"Keep all",previous:"Earlier procedure",scratch:"From scratch",tables:"Tables only"};
data.forEach((v,i)=>el("study").add(new Option(v.title,i)));
el("study").value="2";
function setup(){
 const d=data[Number(el("study").value)],group=el("group");
 group.innerHTML="";group.add(new Option("All conditions","all"));
 d.groups.forEach(s=>group.add(new Option(s.replaceAll("_"," "),s)));
 group.value="all";el("warm").disabled=!d.warm;draw();
}
function draw(){
 const d=data[Number(el("study").value)],filter=el("group").value,offset=el("warm").checked?0:d.warm;
 const rows=d.rows.filter(r=>r[1]>=offset&&(filter=="all"||r[0]==filter));
 function stats(arm,sub){
  const i=d.arms.indexOf(arm),v={e:0,w:0,h:0,ms:0,probes:0,reuse:0};
  for(let r of sub){let [s,t,q,m]=r[2][i];v[s]++;v.ms+=t;v.probes+=q;v.reuse+=Number(["reuse","specialized"].includes(m))}
  return v;
 }
 const table=el("results");table.innerHTML="";
 for(let a of d.arms){
  let v=stats(a,rows);
  table.innerHTML+='<tr class="'+(a=="learned"?"focus":a=="frozen"?"base":"")+'">'+[names[a],v.e+" / "+rows.length,v.w,v.h,(v.ms/1000).toFixed(2),v.probes.toLocaleString("en")].map(x=>"<td>"+x+"</td>").join("")+"</tr>";
 }
 el("caption").textContent=rows.length+" cases. "+(offset?"The first "+offset+" tasks in each history are excluded.":"All tasks included.");
 const metric=el("metric").value,chunk=d.warm?10:12,series=[],labels=[];
 for(let j=offset;j<=Math.max(...rows.map(r=>r[1]));j+=chunk){
  const block=rows.filter(r=>r[1]>=j&&r[1]<j+chunk);
  labels.push((j+1)+"–"+(1+Math.max(...block.map(r=>r[1]))));
  series.push(["frozen","learned"].map(a=>{let v=stats(a,block);return (metric=="exact"?100*v.e:metric=="reuse"?100*v.reuse:v[metric])/block.length}));
 }
 let max=["exact","reuse"].includes(metric)?100:Math.max(...series.flat())*1.12,x=i=>80+i*710/(series.length-1),y=t=>210-175*t/max;
 let html="";
 for(let i=0;i<5;i++){let t=i*max/4;html+='<path d="M56 '+y(t)+'H816" stroke="#e1e6e3"/><text x="45" y="'+(y(t)+5)+'" text-anchor="end">'+t.toFixed(1)+'</text>'}
 labels.forEach((l,i)=>html+='<text x="'+x(i)+'" y="238" text-anchor="middle">'+l+'</text>');
 ["#bb703c","#157967"].forEach((color,k)=>{
  html+='<polyline stroke="'+color+'" stroke-width="3" fill="none" points="'+series.map((v,i)=>x(i)+","+y(v[k])).join(" ")+'"/>';
  series.forEach((v,i)=>html+='<circle cx="'+x(i)+'" cy="'+y(v[k])+'" r="'+(k?4:6)+'" fill="'+color+'"><title>'+v[k].toFixed(2)+'</title></circle>');
 });
 el("plot").innerHTML='<g font-size="13" fill="#435958">'+html+'</g>';
}
el("study").onchange=setup;el("group").onchange=el("warm").onchange=el("metric").onchange=draw;setup();
</script></html>"""
    atomic(relations.OUT/"inspect.html",page.replace("DATA",canonical(data).decode()).encode("utf-8"))


if __name__=="__main__":generate()
