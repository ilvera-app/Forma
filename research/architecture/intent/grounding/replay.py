"""Offline results dashboard. Nothing from the upstream repositories is executed."""
from fetch import D
import json
def load(file):return json.loads((D/(file+'.json')).read_text())
data=[load(k) for k in ('summary','projects','predictions')]
page="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Forma · Grounding lab</title>
<style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui;background:#f6f5ef;color:#14302c;max-width:1070px;margin:auto;padding:5vw 4vw}h1{font-size:clamp(28px,5vw,54px);line-height:1.04;letter-spacing:-.04em;margin:.5em 0}h2{font-size:21px;margin:1.5em 0 .4em}p{max-width:72ch}
small{font-size:13px;font-weight:650;letter-spacing:.08em}select,button{padding:9px 14px;border:1px solid #97ada5;border-radius:6px;color:inherit;background:white;font:inherit;max-width:100%}button{cursor:pointer}button:hover{background:#e2eee8}#label{font-size:1.1em}
.row{display:grid;grid-template-columns: minmax(124px,27%) auto 96px;align-items:center;gap:14px;padding:8px 0;border-bottom:1px solid #dbddd7}i{display:block;background:#166658;height:12px;border-radius:2px}.row b{text-align:right;font-size:14px}.chip{padding:20px;margin-top:12px;border-radius:12px;background:white}nav{display:flex;flex-wrap:wrap;gap:8px}a{color:#085d52}#detail p{word-break:break-word} .warn{color:#994926}@media(max-width:500px){.row{font-size:14px;gap:4px;grid-template-columns:132px auto 75px}.row b{font-size:12px}.chip{padding:12px}}
</style>
<small>FORMA / CHAPTER 4 · RETRIEVAL STUDY</small>
<h1>Which change matches<br>the request?</h1>
<p>499 historical requests across 11 repositories. Each candidate is a real change in the same project. This measures retrieval from an archive. Forma did not generate or run these fixes.</p>
<nav><select id="repo" aria-label="Repository"><option value="">All projects</option></select><select id="metric" aria-label="Rank"><option value="one">First choice</option><option value="three">Top three</option></select></nav>
<section id="bars" class="chip"></section>
<p>Code and tests were available as candidate evidence. The rotated control attaches the wrong change's test outcomes to every candidate. Unchanged tests passed before and after the fix.</p>
<h2>Inspect the exceptions</h2>
<nav><select id="kind" aria-label="Examples"><option value="improve">Outcomes helped</option><option value="harm">Outcomes hurt</option><option value="miss">Both missed</option><option value="all">All requests</option></select><button id="prev">Previous</button><button id="next">Next</button></nav>
<section id="detail" class="chip"></section>
<h2>Two requests at once</h2>
<div id="pair" class="chip"></div>
<p>Artificial pairs of issue titles. Both changes must be recovered. The final comparison tells the model where to separate the requests.</p>
<h2>When the future change is hidden</h2>
<p>Separate file search. The reader can suggest only paths seen at least 90 days earlier by archive date. A hit means at least one path from the eventual patch appears among the suggestions. All projects here includes Flask, giving 500 issues.</p>
<nav><select id="depth" aria-label="File count"><option value="1">Top five files</option><option value="0">First file</option></select></nav>
<div id="future" class="chip"></div>
<p><a href="README.md">Methods and limits</a> · <a href="summary.json">Measurements</a> · <a href="https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified">Public data</a></p>
<script>
const [summary,projects,rows]=DATA;
const [forward,fusion]=LATER;
const $=s=>document.getElementById(s);
function make(tag,text){let e=document.createElement(tag);e.textContent=text;return e}
let which=0; const labels={bm25:'BM25',char:'Character features',rank_mean:'Combined text ranks',code_official:'Code · training split',wrong_links:'Randomized training links',code:'Code · matched control',outcomes:'Outcome names only',grounded:'Code + outcome names',rotated:'Rotated outcomes',unchanged:'Unchanged tests',with_tests:'Also include test diffs'};
for(const r of Object.keys(projects))$('repo').append(make('option',r))
function bar(node,name,count,n,key){
let row=make('div','');row.className='row';let fill=make('i','');fill.style.width=100*count/n+'%';if(key==='grounded')fill.style.background='#ec8241';
row.append(make('span',name),fill,make('b',count+' / '+n));node.append(row)}
function link(id){let [repo,num]=id.split('__');let a=make('a',id);a.href='https://github.com/'+repo+'/'+num.split('-').slice(0,-1).join('-')+'/pull/'+num.split('-').pop();return a}
function show(){
let r=$('repo').value,p=projects[r],n=p?p.n:summary.n,m=p?p.scores:summary.methods;
let old=r?forward.projects[r]:forward.total,newer=r?fusion.projects[r]:fusion.total;
$('future').replaceChildren();for(let [key,label] of Object.entries({path:'Path similarity',linked:'History with outcomes',path_frequency:'Path and frequency',with_code:'Also use issue and code',combined:'Also use outcomes'}))
bar($('future'),label,(newer[key]||old[key])[Number($('depth').value)],old.n,key);
bar($('future'),'Available in archive',old.reachable,old.n,'');
$('bars').replaceChildren();for(const k in labels)bar($('bars'),labels[k],m[k][$('metric').value],n,k);
let pair=p?p.pair:summary.paired;$('pair').replaceChildren();
for(const [k,v] of Object.entries({pooled:'Read together',residual:'Discount explained words',given:'Given boundaries'}))bar($('pair'),v,pair[k],n,k);
let cases=rows.filter(e=>{if(r&&r!==e.repo)return false;
let a=e.predictions.code[1]===1,b=e.predictions.grounded[1]===1;
return {improve:!a&&b,harm:a&&!b,miss:!a&&!b,all:true}[$('kind').value]});
let node=$('detail');node.replaceChildren();if(!cases.length){node.textContent='No matching examples.';return}
which=(which+cases.length)%cases.length;let x=cases[which];
node.append(make('small',(which+1)+' / '+cases.length+' · '+x.repo),make('p','Recorded change'),link(x.id));
for(let key of ['code','grounded','with_tests']){
let [id,rank,tie]=x.predictions[key];let z=make('p',labels[key]+' · recorded change ranked '+rank+(tie?' · top tie':'')+' · first choice ');
if(rank!==1)z.className='warn';z.append(link(id));node.append(z)}}
for(const k of ['repo','metric','kind','depth'])$(k).onchange=()=>{which=0;show()};
$('prev').onclick=()=>{which--;show()};$('next').onclick=()=>{which++;show()};show()
</script>"""
page=page.replace('=LATER;','='+json.dumps([load('forward'),load('fusion')])+';')
(D/'replay.html').write_text(page.replace('=DATA;','='+json.dumps(data,ensure_ascii=True).replace('<','\\u003c')+';'),encoding='utf8')
