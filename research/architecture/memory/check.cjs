const fs=require('fs'),vm=require('vm'),code=fs.readFileSync('explore.html','utf8').split('<script>')[1].split('</script>')[0];
let nodes={};const make=()=>({children:[],value:'',replaceChildren(){this.children=[]},append(d){this.children.push(d)},setAttribute(k,v){this[k]=v}});
nodes.time=make();nodes.time.value=100;const context=vm.createContext({document:{getElementById:k=>nodes[k]??=make(),createElement:make}});
vm.runInContext(code,context);
vm.runInContext(`
for(let n=1;n<=33;n++)show(n);
for(let n=1;n<=100;n++){
 el('time').value=n;browse();
 if(rec.graph.some(([a,b])=>!tree[a]||!tree[b]))throw Error('missing file')
}
for(let n of [10,15,19,29]){
 show(n);if(!el('origin').textContent.includes('blog.py'))throw Error('missing reader');
}
el('repo').onclick();el('search').value='examples/tutorial/flaskr/blog.py';list();
if(!el('scope').textContent.includes('Exact'))throw Error('missing tutorial');
el('story').onclick();show(15);if(el('sql').textContent.includes('author_id'))throw Error('wrong event');
`,context);
console.log('33 events, 100 snapshots, four readers, article selection and missing-scope query checked with a mock DOM');

