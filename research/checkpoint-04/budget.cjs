'use strict';
const base='../../fork_az/guided/proj2/';
const {job,OUT,exit,ser,guard,reseed}=require(base+'box.js');
const L=require(base+'lift.js'), E=require(base+'ireval.js'), N=require(base+'norm.js');
const {createHash}=require('node:crypto');
const rows=[], counts={done:0};
function inc(k){counts[k]=(counts[k]||0)+1}
function code(v){
  if(v!==null && !['number','string','boolean','undefined','bigint'].includes(typeof v))return null;
  if(typeof v==='string' && v.length>190)return null;
  return ser(v,0,new Set());
}
function unit(u){
  const ir=L.liftUnit(u.src);
  const defs=new Set(ir.mod.filter(it=>['fn','val'].includes(it[0])).map(it=>it[1]));
  let main=ir.main;
  if(main[0]==='v'){
    const obj=ir.mod.find(it=>it[1]===main[1] && ['fn','val'].includes(it[0]));
    if(obj)main=obj[2];
  }
  if(!main || main[0]!=='lam')return;
  const sites=[];
  function walk(x){
    if(!Array.isArray(x))return x;
    let y=x.map(walk);
    if(y[0]==='call' && y[1][0]==='v' && defs.has(y[1][1])){
      const id=sites.length;sites.push(y[1][1]);
      return ['call',['g','__cp2hook'],['k',id],y];
    }
    return y;
  }
  const key=createHash('sha256').update(JSON.stringify(N.canon(N.alpha(main,new Map()))).replace(/M\$\d+\$[\w$]+/g,'MOD')).digest('hex');
  const wrapped=walk(main);
  if(!sites.length)return;
  inc('direct');
  ir.main=wrapped;
  let trace,replaceID,value;
  E.GL.set('__cp2hook',(id,v)=>{
    const seen=trace[id];
    if(seen) seen.n++;else trace[id]={v,n:1,prior:trace.map(t=>t?code(t.v):null)};
    return id===replaceID?value:v;
  });
  function run(i,id=-1,v){
    E.resetSteps();E.setLimit(150000);reseed();
    replaceID=id;value=v;trace=[];
    try{
      const f=E.load(ir);
      if(typeof f!=='function')return null;
      const result=code(f(job.inputs[i]));
      if(id>=0 && (!trace[id]||trace[id].n!==1))return null;
      return result;
    } catch(e){return null}
  }
  const data=sites.map(()=>[]);
  for(let i=0;i<job.inputs.length;i++){
    const y=run(i);
    if(y===null)continue;
    if(y!==u.ref[i]){inc('mismatch_unit');return}
    trace.forEach(({v,n,prior},id)=>{
      if(n===1 && code(v)!==null)data[id].push({i,v,y,prior});
    });
  }
  for(const [id,items] of data.entries()){

    const train=items.filter(t=>t.i<24);
    if(train.length<24)continue;
    const pool=[...new Map(train.map(t=>[code(t.v),t.v])).values()].slice(0,10);
    if(pool.length<10)continue;
    const calls=[];
    for(const t of items){
      const ctx=[code(job.inputs[t.i]),code(t.v),...sites.map((_,j)=>t.prior[j]??null)];
      const start=process.hrtime.bigint();
      const ys=pool.slice(0,t.i<24?10:4).map((v,k)=>t.i<24 && (k===2||k===3)?null:run(t.i,id,v));
      const ns=Number(process.hrtime.bigint()-start);
      if(ys.some((y,k)=>!(t.i<24 && (k===2||k===3))&&code(pool[k])===code(t.v)&&y!==t.y)){inc('repeat_mismatch');return}
      calls.push({i:t.i,ctx,y:t.y,ys,ns});
    }
    rows.push({pkg:u.pkg,name:u.name,id:u.id,key,site:id,pool:pool.map(code),calls});
    inc('sites');
  }
}
for(const u of job.units){
  counts.done++;
  if(!guard(()=>unit(u),1800))inc('guard');
}
OUT(JSON.stringify({counts,rows}));exit(0);

