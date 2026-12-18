import { table, fileOf, makeLoader, L } from './common.mjs';
import { restructure } from './rules.mjs';
import { listPass, hooks } from './stmts.mjs';
import { loopPass } from './loops.mjs'; hooks.loop = loopPass;
const row = table.find(r=>r.lib==='ngeohash'&&r.name==='bboxes'); const f = fileOf(row);
const a = makeLoader(null); const fo = a.get(f,'bboxes');
const b = makeLoader((p)=>p.map(s=>{ if(['directive','import','export','empty'].includes(s[0])) return s; let c=s; for(let r=0;r<2;r++){ c=listPass(c,c); c=restructure(c).term;} return c;})); const fn_ = b.get(f,'bboxes');
for (const args of [[-10,-10,10,10,2],[0,0,40,40,3],[-5,3,12,50,3]]) {
  L.ctx.cap = 1e9; L.ctx.steps=0; let r1,r2; try{ r1 = JSON.stringify(fo(...args)).length; }catch(e){r1=String(e)} const s1=L.ctx.steps; L.ctx.steps=0; try{ r2 = JSON.stringify(fn_(...args)).length;}catch(e){r2=String(e)} const s2=L.ctx.steps; console.log(args.join(','), 'orig steps', s1, 'new steps', s2, r1===r2?'same':'DIFF', r1, r2);
}
for (const args of [["neighbors",[0,872,39,8,927],true,null,3]]) {
  L.ctx.cap = 1e9; L.ctx.steps=0; let r1,r2; try{ r1 = JSON.stringify(fo(...args)).length; }catch(e){r1=String(e)} const s1=L.ctx.steps; L.ctx.steps=0; try{ r2 = JSON.stringify(fn_(...args)).length;}catch(e){r2=String(e)} const s2=L.ctx.steps; console.log('weird', 'orig steps', s1, 'new steps', s2, r1===r2?'same':'DIFF', r1, r2);
}
