const fs=require('fs'),vm=require('vm');
const code=fs.readFileSync('replay.html','utf8').split('<script>')[1].split('</script>')[0]
const nodes={}
const node=()=>({children:[],value:'',append(...a){this.children.push(...a)},replaceChildren(...a){this.children=a}})
const el=k=>nodes[k]??=node()
Object.entries({group:'multi',cohort:'all',budget:'10',change:'all'}).forEach(([k,v])=>el(k).value=v)
vm.runInNewContext(code,{document:{createElement:node,getElementById:el},Option:function(text,value){return {text,value}}})
function validate(a,b){
  const pair=nodes.cards.children.slice(0,2).map(c=>c.children[1].textContent)
  if(pair[0]!==a||pair[1]!==b) throw Error(pair)
}
validate('51 / 182','59 / 182')
nodes.budget.value='5'
nodes.budget.onchange()
validate('34 / 182','21 / 182')
let count=0
for(const b of ['5','10']){
 nodes.budget.value=b;nodes.budget.onchange()
 for(const method of nodes.method.children) for(const g of ['single','multi','possible','all'])
 for(const c of ['python','transfer','all']) for(const f of ['win','loss','both','all']){
  nodes.method.value=method.value; nodes.group.value=g;nodes.cohort.value=c;nodes.change.value=f
  nodes.change.onchange();nodes.next.onclick();nodes.back.onclick()
  if(f==='all' && nodes.results.children.length!==2)throw Error('missing lists')
  count++
 }
}
console.log(count,'control combinations passed')
