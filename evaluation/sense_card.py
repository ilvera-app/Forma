"""Build a standalone scorecard. No private tests, source code or hidden labels."""
from forma.paths import *
D=HOME/"results/contrast-v1"
def main():
    series={}
    for k,t in read(D/"adaptive/scores.json").items():
        series[k]=t["totals"]
    report="""<!doctype html><meta charset=utf-8><title>Forma | Evidence and transfer</title>
<meta name=viewport content="width=device-width,initial-scale=1">
<style>
body{background:#101a24;color:#eef3f6;font:17px/1.5 system-ui;max-width:950px;margin:6vh auto;padding:0 20px}
h1{font-size:clamp(28px,5vw,52px);line-height:1.04;margin:15px 0;letter-spacing:-.04em}
h2{font-size:23px;margin:12px 0}article{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0}
section,article div{background:#192d3d;border:1px solid #2e4657;border-radius:13px;padding:18px}
article div{min-width:170px;flex:1}strong{font-size:30px;display:block;color:#a8cee4}
small{color:#adcae0;letter-spacing:1px}p,footer{color:#c4d7e4}
select{font:inherit;background:#101a24;color:white;border:1px solid #56748a;border-radius:6px;padding:8px;max-width:100%;margin:5px 6px 6px 0}
.bar{margin:18px 0}.bar span{float:right}i{height:12px;border-radius:3px;display:block;background:#2e495d;margin:6px 0;overflow:hidden}b{display:block;height:100%;background:#79edbd}
label{display:inline-block}footer{margin-top:24px}em{font-style:normal;color:#82f4c2}
</style>
<small>FORMA &nbsp; / &nbsp; RESEARCH SCORECARD</small>
<h1>What did Forma learn?</h1>
<article><div>V1 · fixed information<strong>79.61%</strong>1,019 / 1,280 retained</div><div>V1 · new candidate<strong>78.91%</strong>1,010 / 1,280</div><div>V2 · issue text only<strong>0 / 72</strong>0 / 30 on new reports</div></article>
<section>
<small>SEPARATE EXPERIMENT &nbsp; / &nbsp; EXTRA OBSERVATIONS</small>
<h2>How much does seeing nearby outcomes help?</h2>
<p>Forma can ask a simulator to show what changes when it alters inputs. It cannot query any of the eight choices or request their success labels.</p>
<label>Panel<br><select id=panel><option value=fresh>Fresh worlds</option><option value=alternate>Different mechanisms</option><option value=original>Original worlds</option></select></label>
<label>Domain<br><select id=domain><option value=all>All domains</option><option value=sequence>Temporal</option><option value=program>Program</option><option value=arithmetic>Arithmetic</option><option value=spatial>Spatial</option><option value=intervention>Intervention</option></select></label>
<div id=bars></div>
<p id=detail></p></section>
<h2>Where it still fails</h2>
<p>The new V2 reports came from three repositories. Forma reproduced two historical changes from 30 reports, then submitted no verified repair. The untrained control matched one change on nearby inputs but lacked an independent maintainer test.</p>
<p>The corrected optimizer lost no protected training wins over five updates. On a repeated panel of 180 unfamiliar problems, first-choice wins started and ended at 55. Top-five coverage rose from 78 to 84.</p>
<footer>These measurements answer different questions. Extra observations are excluded from both official scores. Follow-up fixes made after inspection receive no blind credit.</footer>
<script>
const data=DATA,el=s=>document.getElementById(s);
function draw(){
 const name=el('domain').value,t=data[el('panel').value][name],n=name==='all'?1280:256;
 const rows=[['base','No extra probes'],['random','Random · up to 384'],['early','Targeted · up to 192'],['active','Targeted · up to 384']];
 el('bars').innerHTML=rows.map(([k,label])=>{
 let pct=(100*t[k][0]/n).toFixed(2);
 return '<div class=bar><span>'+pct+'%</span>'+label+'<i><b style="width:'+pct+'%;background:'+(k==='random'||k==='base'?'#86b4d7':'#79edbd')+'"></b></i><small>'+t[k][0]+' of '+n+' correct · '+(t[k][1]/n).toFixed(1)+' average extra probes</small></div>'
 }).join('');
 const gain=(t.active[0]-t.base[0]);
 el('detail').textContent='Targeted probing changed total correct choices by '+(gain>0?'+':'')+gain+'. Different stopping points mean the average number of probes varies.'
}
el('panel').onchange=el('domain').onchange=draw;draw()
</script>"""
    atomic(D/"scorecard.html",report.replace("=DATA,","="+canonical(series).decode()+",").encode())
if __name__=="__main__":main()
