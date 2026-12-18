import { table, fileOf, makeLoader, findTarget } from './common.mjs';
const ld = makeLoader(null);
const LOOPS = new Set(['while','dowhile','for','forof','forin']);
let k=0;
const walk=(t,nm)=>{ if(!Array.isArray(t)){ if(t&&typeof t==='object'&&t.params) walk(t.body,nm); return;} if(LOOPS.has(t[0])){ k++; console.log(nm, t[0], JSON.stringify(t).slice(0,330)); } for(const x of t) if(x&&typeof x==='object') walk(x,nm); };
for (const row of table){ const f=fileOf(row); ld.load(f); const fn=findTarget(ld.progs.get(f),row.name); walk(fn.body,row.lib+'/'+row.name);} 
