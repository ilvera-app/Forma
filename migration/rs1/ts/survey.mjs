import { table, fileOf, makeLoader, findTarget } from './common.mjs';
const ld = makeLoader(null); const C={}; const ex={};
const inc=(k,t)=>{C[k]=(C[k]||0)+1; if(!ex[k]) ex[k]=JSON.stringify(t).slice(0,200);};
const isRet=s=>s&&(s[0]==='return'||s[0]==='throw'||s[0]==='break'||s[0]==='continue');
const lastTerm=s=>{ if(!s) return false; if(isRet(s)) return true; if(s[0]==='block'&&s[1].length) return lastTerm(s[1][s[1].length-1]); if(s[0]==='if'&&s[2]&&s[3]) return lastTerm(s[2])&&lastTerm(s[3]); return false;};
const walk=(t)=>{ if(!Array.isArray(t)){ if(t&&typeof t==='object'&&t.params){ walk(t.body); for(const p of t.params) walk(p.def);} return;}
 if(typeof t[0]==='string'){
  const g=t[0];
  if(g==='un'&&t[1]==='not'&&t[2][0]==='un'&&t[2][1]==='not') inc('notnot',t);
  if(g==='un'&&t[1]==='not'&&t[2][0]==='bin'&&['seq','sne','leq','lne'].includes(t[2][1])) inc('not-eq',t);
  if(g==='un'&&t[1]==='not'&&(t[2][0]==='and'||t[2][0]==='or')) inc('not-andor',t);
  if(g==='or'&&t[1][0]==='bin'&&t[1][1]==='seq'&&t[2][0]==='bin'&&t[2][1]==='seq') inc('or-seq-seq',t);
  if(g==='and'&&t[1][0]==='bin'&&t[1][1]==='sne'&&t[2][0]==='bin'&&t[2][1]==='sne') inc('and-sne-sne',t);
  if(g==='cond'&&(t[2][0]==='bool'||t[3][0]==='bool')) inc('cond-bool',t);
  if(g==='cond'&&JSON.stringify(t[1])===JSON.stringify(t[2])) inc('cond-c-c',t);
  if(g==='if'&&t[3]&&lastTerm(t[2])) inc('else-after-term',t);
  if(g==='if'&&t[3]==null&&t[2][0]==='return') inc('if-return-noelse',t);
  if(g==='if'&&t[1][0]==='bool') inc('if-const',t);
  if(g==='block'&&t[1].length===1&&!['let','const','var','fndecl','multi'].includes(t[1][0][0])) inc('block1',t);
  if(g==='block'&&t[1].some(s=>s[0]==='block')) inc('nested-block',t);
  if(g==='block'){ for(let i=0;i<t[1].length-1;i++) if(isRet(t[1][i])) inc('dead-after',t); }
  if(g==='block'){ for(let i=0;i<t[1].length-1;i++) if(t[1][i][0]==='if'&&!t[1][i][3]&&lastTerm(t[1][i][2])&&t[1][i+1]&&t[1][i+1][0]==='return'&&i+2===t[1].length) inc('if-ret-ret',t); }
  if(g==='if'&&t[3]&&t[2][0]==='return'&&t[3][0]==='return') inc('if-ret-else-ret',t);
  if(g==='if'&&t[3]&&t[2][0]==='block'&&t[2][1].length===1&&t[2][1][0][0]==='return'&&t[3][0]==='block'&&t[3][1].length===1&&t[3][1][0][0]==='return') inc('if-ret-else-ret-blk',t);
  if(g==='bin'&&t[2][0]==='num'&&t[3][0]==='num') inc('constfold-num',t);
  if(g==='bin'&&t[2][0]==='str'&&t[3][0]==='str') inc('constfold-str',t);
  if(g==='bin'&&['mul','sub','div'].includes(t[1])&&(t[3][0]==='num'&&t[3][1]===1||t[3][0]==='num'&&t[3][1]===0&&t[1]==='sub')) inc('alg-id',t);
  if(g==='bin'&&t[1]==='add'&&t[3][0]==='num'&&t[3][1]===0) inc('add0',t);
  if(g==='bin'&&t[1]==='bor'&&t[3][0]==='num'&&t[3][1]===0) inc('bor0',t);
  if(g==='assign'&&t[1]==='='&&t[2][0]==='var'&&t[3][0]==='bin'&&t[3][2][0]==='var'&&t[3][2][1]===t[2][1]) inc('x=x op y',t);
  if(g==='expr'&&t[1][0]==='assign'&&t[1][1]==='='&&t[1][3][0]==='cond') inc('assign-cond',t);
  if(g==='if'&&t[3]&&t[2][0]==='block'&&t[3][0]==='if') inc('else-if-chain',t);
  if(g==='un'&&t[1]==='not'&&t[2][0]==='un'&&t[2][1]==='not'&&0) {}
  if(g==='and'||g==='or'){ if(JSON.stringify(t[1])===JSON.stringify(t[2])) inc('andor-same',t);}
  if(g==='fndecl'||g==='fn') inc('fn',t);
 }
 for(const x of t) if(x&&typeof x==='object') walk(x); };
for (const row of table){ const f=fileOf(row); ld.load(f); const fn=findTarget(ld.progs.get(f),row.name); walk(fn.body);} 
console.log(C); for(const k in ex) if(k!=='fn') console.log(k, ex[k]);
