"""Build the offline viewer exclusively from recorded probes and public inputs."""
from evaluation.journeys import cases
from forma.paths import *
D=HOME/"results/process-v1/transfer"
P=STATE/"process-v1/transfer"
rows=[]
for i,job in enumerate(read(D/"spec.json")["jobs"]):
    seen={}
    for j,(cmd,obs,start,goal,_,opt) in enumerate(cases(*job)):
        if j%5==0:
            f=P/f"{i}-{j//5}.json"
            require(sha(f)==read(D/f"lock{j//5}.json")["journals"][i],"lock")
            raw=read(f)["records"]
        out=raw[j%5]
        obj=out["agent"]
        seen.update({(s,a):t for s,a,t in obs})
        trace=[]
        for s,a,t in obj["calls"]:
            trace.append([s,a,t,seen.get((s,a))])
            seen[s,a]=t
        require(sum(p!=None and p!=t for s,a,t,p in trace)==obj["mismatch"],"mismatch count")
        rows.append(dict(w=i,j=j,k=job[0],start=start,goal=goal,opt=opt,trace=trace,path=obj["path"],
                         mismatch=obj["mismatch"],scores=[out[k]["path"]is not None for k in ("initial","round1","agent")]))
html="""<!doctype html><meta charset=utf-8><title>Forma | Route replay</title>
<meta name=viewport content="width=device-width, initial-scale=1">
<style>
body{background:#101b24;color:#eef6fa;font:17px/1.5 system-ui;margin:5vh auto;padding:0 20px;max-width:980px}
h1{font-size:clamp(28px,5vw,50px);letter-spacing:-.05em;margin:8px 0}
small,footer{color:#afc3cf} b{color:#73efbd}em{color:#ffb584;font-style:normal}
select,button{padding:10px;border:1px solid #617986;background:#1a303d;color:white;border-radius:6px;margin:3px;font-size:16px}
section{margin:18px 0;padding:20px;background:#1b303f;border-radius:12px}
#bars{display:flex;height:70px;gap:2px;align-items:end;margin:18px 0}
i{flex:1;background:#82b5df;height:40%}i.ok{background:#73efbd;height:65%}i.bad{background:#ffa365;height:100%}
input{width:100%;accent-color:#73efbd}
pre{white-space:pre-wrap;max-height:300px;overflow:auto;color:#cddde7;font-size:15px}
</style><small>FORMA &nbsp; / &nbsp; PERSISTENT SEARCH &nbsp; / &nbsp; OFFLINE AUDIT</small>
<h1>How did it find the route?</h1>
<p>710 of 960 goals reached. Each episode starts with 32 examples and allows 192 additional probes. The controls change in episode 6. The solver receives no shortest path.</p>
<select id="filter"><option>All attempts</option><option>Verified</option><option>Failed</option><option>Recovered after conflict</option></select>
<select id="which"></select><button id="next">Next →</button>
<section><div id="summary"></div><div id="bars"></div>
<small>Blue marks a new probe, <b>green</b> confirms a memory and <em>orange</em> contradicts it.</small>
<input type=range id="pos" min=1 value=1><div id="readout"></div></section>
<div id="outcome"></div><pre id="path"></pre>
<footer>The first example is the longest successful recovery. The list includes every attempt. A probe checks one action from a reachable state. The route can include edges established by the original examples. State numbers are identifiers.</footer>
<script>
const data=DATA, el=id=>document.getElementById(id), filter=el('filter'), which=el('which'), pos=el('pos');
function load(){
 which.replaceChildren();
 data.forEach((r,i)=>{
 if([true,!!r.path,!r.path,!!r.path&&r.mismatch>0][filter.selectedIndex])
 which.add(new Option('#'+r.w+' / '+(r.j+1)+' · '+r.k+' · '+(r.path?'verified':'failed'),i))
 });show()
}
function show(){
 const r=data[+which.value];
 el('summary').innerHTML='State '+r.start+' → '+r.goal+' &nbsp; · &nbsp; Shortest possible '+r.opt+' &nbsp; · &nbsp; '+r.trace.length+' probes &nbsp; · &nbsp; '+r.mismatch+' conflicts<br>Before training / round 1 / round 4 &nbsp; '+r.scores.map(x=>x?'<b>solved</b>':'<em>failed</em>').join(' / ');
 el('bars').innerHTML=r.trace.map(([s,a,t,p],i)=>'<i title="Probe '+(i+1)+'" class="'+(p===null?'':p===t?'ok':'bad')+'"></i>').join('');
 pos.max=Math.max(1,r.trace.length);pos.value=Math.max(1,r.trace.findIndex(([s,a,t,p])=>p!==null&&p!==t)+1);inspect();
 el('outcome').innerHTML=r.path?'<b>Verified route · '+r.path.length+' actions</b>':'<em>No verified route within budget</em>';
 el('path').textContent=(r.path||[]).map(([s,a,t],i)=>(i+1)+'.  '+s+'  — action '+a+' →  '+t).join('\\n')
}
function inspect(){
 const r=data[+which.value],i=+pos.value-1,o=r.trace[i];
 Array.from(el('bars').children).forEach((v,j)=>v.style.opacity=j===i?1:.45);
 el('readout').textContent=o?'Probe '+(i+1)+' · State '+o[0]+' · Action '+o[1]+' · Remembered '+(o[3]??'unknown')+' · Observed '+o[2]:'Only initial examples needed'
}
pos.oninput=inspect;which.onchange=show;filter.onchange=load;el('next').onclick=()=>{which.selectedIndex=(which.selectedIndex+1)%which.length;show()};
load();which.value=478;show()
</script>"""
atomic(D.parent/"replay.html",html.replace("=DATA,","="+canonical(rows).decode()+",").encode())
