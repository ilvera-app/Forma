"""Offline reviewer. No language model or action execution in the browser."""
import json
from pathlib import Path
D=Path(__file__).parent
rows=[]
def add(file,predictions,names):
    for i,line in enumerate((D/file).read_text().splitlines()):
        group,focus,keys,turn=line.split('|')
        def labels(edges):
            return sorted({str(j)+('!' if v==2 else '')+task for j,task,v,*_ in edges})
        def display(values):
            return [names[int(k[0])]+' · '+('avoid ' if k[1]=='!' else '')+k[1:].strip('!') for k in sorted(values)]
        ref=display(keys.split())
        methods={k:display(labels(v[i])) for k,v in predictions.items() if i<len(v)}
        rows.append(dict(turn=turn,group=group,focus=names[int(focus)],reference=ref,outputs=methods,trial=file))
a=json.loads((D/'predictions.json').read_text())
b=json.loads((D/'transfer-edges.json').read_text())
c=json.loads((D/'mask-edges.json').read_text())
add('mask.txt',c['fresh'],['Pine','Elm'])
add('transfer.txt',{**c['follow'],**b['fresh']},['Raven','Lily','Echo'])
add('trial.txt',{**c['initial'],**b['regression'],'previous':a['previous']},['Willow','Copper','Flint'])
page="""<!doctype html><meta charset="utf-8"><title>Forma · Intent lab</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{margin:5% auto;padding:0 6%;max-width:980px;background:#101722;color:#edf3f7;font:17px/1.5 system-ui}
small,b{color:#7edbc5}h1{font-size:clamp(28px,5vw,46px);line-height:1.15}button,select{background:#203248;border:1px solid #53667c;padding:10px;color:white;font:inherit;border-radius:8px}nav{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
article{border-top:1px solid #324458;padding:15px 0;display:grid;grid-template-columns:30% auto;gap:10px}
em{display:block;color:#ffb996;font-size:14px}p{color:#b4c8db}#prompt{min-height:90px}
</style><small>FORMA / CHAPTER 4 · READ-ONLY REPLAY</small>
<h1>What did the request mean?</h1><p>Browse 156 authored cases. All outputs are proposals. Nothing runs.</p>
<nav><button id="prev">←</button><button id="next">→</button><select id="pick"></select><button id="miss">Next masked error</button></nav>
<p id="source"></p><h2 id="prompt"></h2><section id="answers"></section>
<p>Masked and visible use an explicit action vocabulary. Original uses pretrained language features. Guided also sees matches before choosing words. Blind omits this cue during training. Disabled removes it only at evaluation. Random uses untrained word vectors. Previous uses five fixed task slots.</p>
<script>
const data=DATA, el=id=>document.getElementById(id);
let index=0;
function add(tag,t){const n=document.createElement(tag);n.textContent=t;return n}
data.forEach((v,i)=>el('pick').append(add('option',(i+1)+' · '+v.group)));
function show(i){
index=(i+data.length)%data.length;let r=data[index];el('pick').selectedIndex=index;
el('source').textContent=r.trial+' / selected item · '+r.focus;el('prompt').textContent=r.turn;el('answers').replaceChildren();
for(const [name,values] of Object.entries({reference:r.reference,...r.outputs})){
let row=add('article',''),label=add('b',name),block=add('div','');
if(name!=='reference'&&JSON.stringify(values)!==JSON.stringify(r.reference))label.append(add('em','Mismatch'));
row.append(label,block);(values.length?values:['No proposed action']).forEach(v=>block.append(add('div',v)));el('answers').append(row)
}}
el('prev').onclick=()=>show(index-1);el('next').onclick=()=>show(index+1);
el('pick').onchange=()=>show(el('pick').selectedIndex);
el('miss').onclick=()=>{for(let n=1;n<=data.length;n++){let r=data[(index+n)%data.length];if(JSON.stringify(r.reference)!==JSON.stringify(r.outputs.masked)){show(index+n);break}}};
show(2)
</script>"""
assert len(rows)==156
(D/'replay.html').write_text(page.replace('=DATA,','='+json.dumps(rows).replace('<','\\u003c')+','),encoding='utf8')
