import { loadRows } from './lib.ts';
import { readFn } from './read.ts';
const rows = loadRows().filter(r=>r.obj);
const seen = new Set<string>();
for (const r of rows) { const k=r.src.replace(/\s+/g,' '); if (seen.has(k)) continue; seen.add(k); const t=Date.now(); const {wish}=readFn(r); console.log(r.id, k.slice(0,70), '|', wish.ret, wish.queries, (Date.now()-t)+'ms', 'consts', wish.consts.slice(0,14).join(' '), wish.cant??''); }
