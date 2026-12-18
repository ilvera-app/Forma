import { table, fileOf, makeLoader, findTarget } from './common.mjs';
import { st } from './show.mjs';
const ld = makeLoader(null);
const walk=(t,nm)=>{ if(!Array.isArray(t)){ if(t&&typeof t==='object'&&t.params) walk(t.body,nm); return;} if(t[0]==='for'||t[0]==='forof'||t[0]==='dowhile'){ console.log('## '+nm+'\n'+st(t,0).slice(0,500)); return;} for(const x of t) if(x&&typeof x==='object') walk(x,nm); };
for (const row of table){ const f=fileOf(row); ld.load(f); const fn=findTarget(ld.progs.get(f),row.name); walk(fn.body,row.lib+'/'+row.name);} 
