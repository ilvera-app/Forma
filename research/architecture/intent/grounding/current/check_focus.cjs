// Exercise all controls in the self-contained HTML. This does not test pixel layout.
const fs=require('fs'),vm=require('vm'),code=fs.readFileSync('focus.html','utf8').split('<script>')[1].split('</script>')[0]
const nodes={}
function node(){return {children:[],style:{},value:'',append(...args){this.children.push(...args)},replaceChildren(...args){this.children=args}}}
const el=k=>nodes[k]??=node()
el('group').value='transfer'
el('kind').value='all'
el('limit').value='5'
vm.runInNewContext(code,{document:{createElement:node,getElementById:el},Option:function(text,value){return {text,value}}})
let count=0
for(const group of ['extra','transfer','python','miss']){
    nodes.group.value=group
    nodes.group.onchange()
    for(const entry of nodes.repo.children){
        nodes.repo.value=entry.value
        for(const depth of ['1','5','10'])for(const kind of ['all','fixed','lost','both','gain','cost']){
            nodes.limit.value=depth
            nodes.kind.value=kind
            nodes.kind.onchange()
            nodes.next.onclick()
            nodes.back.onclick()
            if(nodes.scores.children.length<6 || !nodes.scores.children.every(r=>!r.children[1].style.width.includes('NaN')))throw Error('Missing ranking')
            if(kind==='all'&&!nodes.detail.children.length)throw Error('Missing details')
            count++
        }
    }
}
console.log(count,'control combinations passed')
