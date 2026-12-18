from pathlib import Path
import json
D=Path(__file__).parent
def load(k):return json.loads((D/(k+'.json')).read_text())
report=load('report')
grades={r['id']:r for r in load('grades')}
cases=[]
for r in load('predictions'):
    g=grades[r['id']]
    g.update(paths={k:[a[0] for a in v[:5]] for k,v in r['predictions'].items()},
             base=r['commit'],size=r['count'])
    cases.append(g)
page="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Forma · Find the source</title><style>
*{box-sizing:border-box}body{background:#101820;color:#eef3f8;font:16px/1.5 system-ui;max-width:1060px;margin:auto;padding:4vw}
small{color:#8edfc8;letter-spacing:1px}h1{font-size:clamp(28px,5vw,52px);line-height:1.04;letter-spacing:-.04em}p{color:#cad6da;max-width:78ch}
a{color:#9fe6d1}button,select{background:#233544;color:white;border:1px solid #576979;border-radius:8px;font:inherit;padding:9px;max-width:100%}
button{cursor:pointer}nav{display:flex;flex-wrap:wrap;gap:8px}article{padding:18px;background:#1a2934;border-radius:10px;margin:12px 0}
.stat{display:grid;grid-template-columns:31% 1fr 24%;align-items:center;margin:10px 0;gap:7px}.stat b{text-align:right;font-size:14px}.stat i{display:block;height:11px;background:#7796cc;border-radius:4px}
#lists{display:grid;gap:15px;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr))}section{overflow-wrap:anywhere}code{display:block;padding:7px 0;border-top:1px solid #3c5163;font-size:14px}.hit{color:#8edfc8}.miss{color:#ffbd9a}h3{margin:8px 0}#detail{overflow-wrap:anywhere}
</style><small>FORMA / CHAPTER 4 · REPLAY</small>
<h1>Where should Forma look?</h1>
<p>Could Forma find a file that a later fix touched using only the issue, the base revision and earlier experience? Every case counts. Green paths matched the later patch. No code ran in the projects.</p>
<nav><select id="group" aria-label="Cohort"><option value="transfer">Transfer · 18 new repositories</option><option value="python">Python · 12 repositories</option><option value="miss">Missing from earlier history</option></select><select id="repo" aria-label="Project"></select><select id="limit" aria-label="Budget"><option value="5">Top five</option><option value="1">First file</option><option value="10">Top ten</option></select></nav>
<article id="scores"></article>
<p>The learned readers train on other projects. The history control moves the same signals to different files. The date-based extension is available only in the Python cohort.</p>
<h2>Check individual decisions</h2>
<nav><select id="kind" aria-label="Example type"><option value="all">All requests</option><option value="fixed">History helped</option><option value="lost">History hurt</option><option value="both">Both missed</option><option value="gain">Learned source beat BM25</option><option value="cost">BM25 beat learned source</option></select><button id="back">Previous</button><button id="next">Next</button></nav>
<article id="detail"></article><p><a href="README.md">Study notes</a> · <a href="protocol.md">Frozen gates</a> · <a href="report.json">Counts and intervals</a></p>
<script>
const data=DATA;
const el=id=>document.getElementById(id);
function tag(t,text){const n=document.createElement(t);n.textContent=text;return n}
let index=0;
const labels={path:'Path search',bm25:'Source BM25',history:'History only',source:'Learned source',recent:'Source + history',wrong_history:'Misplaced history',extended:'Also older outcomes'};
function pool(){return data.filter(r=>el('group').value==='miss'?r.archive_miss:r.cohort===el('group').value)}
function reset(){let r=el('repo');r.replaceChildren(new Option('All repositories',''));for(let v of [...new Set(pool().map(x=>x.project))].sort())r.append(new Option(v,v));r.value='';index=0;show()}
function show(){
let rows=pool().filter(r=>!el('repo').value||r.project===el('repo').value),n=rows.length,k=+el('limit').value;
const box=el('scores');box.replaceChildren();
for(const [id,title] of Object.entries(labels)){
if(!n||!(id in rows[0].ranks))continue;
let hits=rows.filter(r=>r.ranks[id]<=k).length;
const row=tag('div',''),bar=tag('i','');row.className='stat';bar.style.width=100*hits/n+'%';
if(id==='source')bar.style.background='#89e0c3';
row.append(tag('span',title),bar,tag('b',hits+' / '+n+' · '+(100*hits/n).toFixed(1)+'%'));box.append(row)}
rows=rows.filter(r=>{let a=r.ranks.source<=k,b=r.ranks.recent<=k,c=r.ranks.bm25<=k;
return {all:true,fixed:!a&&b,lost:a&&!b,both:!a&&!b,gain:!c&&a,cost:c&&!a}[el('kind').value]});
const detail=el('detail');detail.replaceChildren();if(!rows.length){detail.textContent='No such requests in this selection.';return}
index=(index+rows.length)%rows.length;let r=rows[index];
detail.append(tag('small',(index+1)+' / '+rows.length+' · '+r.size+' candidate files'),tag('h3',r.id));
let link=tag('a','Inspect the pre-fix tree on GitHub');link.href='https://github.com/'+r.project+'/tree/'+r.base;detail.append(link);
detail.append(tag('p','Paths in the subsequent solution'));for(let p of r.gold)detail.append(tag('code',p));
let lists=tag('div','');lists.id='lists';for(let id of ['bm25','source','recent']){
let block=tag('section','');block.append(tag('h3',labels[id]),tag('small',r.ranks[id]>10?'Outside top ten':'First match at '+r.ranks[id]));
for(let path of r.paths[id]){let line=tag('code',path);if(r.gold.includes(path))line.className='hit';block.append(line)}
lists.append(block)}
detail.append(lists,tag('p','Five suggestions per reader are shown. The rank above each list includes all ten recorded positions.'))}
el('group').onchange=reset;for(let key of ['repo','limit','kind'])el(key).onchange=()=>{index=0;show()};
el('next').onclick=()=>{index++;show()};el('back').onclick=()=>{index--;show()};reset()
</script>"""
(D/'replay.html').write_text(page.replace('=DATA;','='+json.dumps(cases).replace('<','\\u003c')+';'),encoding='utf8')
