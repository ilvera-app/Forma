import { table, fileOf, makeLoader, findTarget, metrics } from './common.mjs';
const ld = makeLoader(null); let found=0, miss=[]; const tot={nodes:0,loops:0,mutable:0,hof:0};
for (const row of table) { const f = fileOf(row); try { ld.load(f); } catch(e){ miss.push(row.lib+'/'+row.name+' LOADERR '+e.message.slice(0,60)); continue;} const fn = findTarget(ld.progs.get(f), row.name); if(!fn){miss.push(row.lib+'/'+row.name);continue;} found++; const m=metrics(fn); for(const k in tot) tot[k]+=m[k]; }
console.log(found, tot, miss);
