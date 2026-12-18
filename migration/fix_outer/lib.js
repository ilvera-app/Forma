'use strict';
const S=require('./synth.js');
const {ser,same,CORE,HOF,search,lamFn,buildPool,evalProg,show}=S;
function rng(seed){let s=seed>>>0;return ()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
const NEDGE=[0,-0,1,-1,NaN,Infinity,-Infinity,0.5,-0.5,1.5,2.5,-2.5,0.49999999999999994,1e21,-1e-7,255,3.7,-3.7];
const SEDGE=['',' ','  a  ','\t\n x',' a ',' b','﻿c','​d','᠎','ß','Σ','ΑΣ','aΣ b','😀','a😀','İ','ǆ','ﬃ','Abc Def','abc','ab','b','a','xx','a b',' x ','\u0085y','\u001fz','1','-5','0x1F',' 12abc','+7','  -3.5e2','Z','é'];
const ALPH=['a','b','c','A','Z',' ','\t','\n',' ',' ','-','0','1','9','é','ß','Σ','x',',','.','😀'];
const rint=(R,lo,hi)=>lo+Math.floor(R()*(hi-lo+1));
const pick=(R,a)=>a[Math.floor(R()*a.length)];
const G={
 n:R=>R()<0.7?rint(R,-3,8):pick(R,NEDGE),
 s:R=>{let r='';const n=rint(R,0,6);for(let i=0;i<n;i++)r+=pick(R,ALPH);return r},
 ln:R=>{const n=rint(R,0,5),r=[];for(let i=0;i<n;i++)r.push(G.n(R));return r},
 ls:R=>{const n=rint(R,0,4),r=[];for(let i=0;i<n;i++){r.push(pick(R,['a','b','','x y','1','Q']))}return r},
 b:R=>R()<0.5};
// fresh inputs for a target: random + edge combos
function makeSets(t){
 const mk=(seed,nr)=>{const R=rng(seed),out=[];
  for(let i=0;i<nr;i++)out.push(t.gen?t.gen(R):t.params.map(([,ty])=>G[ty](R)));
  // edge combos: each param one edge, others random
  for(let p=0;p<t.params.length;p++){const ty=t.params[p][1];
    const edges=t.edges&&t.edges[p]?t.edges[p]:(ty==='n'?NEDGE:ty==='s'?SEDGE:ty==='ln'?[[],[NaN],[0,-0],[-0,0],[NaN,1],[1,NaN],[Infinity,-Infinity],[3,1,2],[0.5,0.5],[-0],[1,1,1],[2,1,2]]:ty==='ls'?[[],[''],['a'],['a','b'],['b','a','b'],['',' ']]:[true,false]);
    for(const e of edges)for(let k=0;k<(seed%2?3:4);k++){const a=t.gen?t.gen(R):t.params.map(([,y])=>G[y](R));a[p]=e;out.push(a)}}
  return out};
 return {train:()=>mk(1001,28).slice(0,28), A:mk(777,1500), B:mk(999,1500)};
}
function callOracle(t,args){try{const r=t.oracle(...JSON.parse(JSON.stringify(args,(k,v)=>typeof v==='number'&&!isFinite(v)||Object.is(v,-0)?{$:String(v)}:v),(k,v)=>v&&v.$!==undefined?Number(v.$==='-0'?-0:v.$):v));return {ok:true,v:r}}catch(e){return {ok:false}}}
// deep-copy args safely (preserve NaN/-0)
const cp=a=>Array.isArray(a)?a.map(cp):a;
function ask(t,args){try{return {ok:true,v:t.oracle(...cp(args))}}catch(e){return {ok:false}}}
function consts(t,probes,outs){
 const C={n:[0,1,-1,Infinity,-Infinity,NaN],s:['',' '],b:[],ln:[[]],ls:[[]]};
 const addc=(ty,v)=>{if(!C[ty].some(x=>same(x,v)))C[ty].push(v)};
 let cs=0,cn=0;
 for(let i=0;i<probes.length;i++){const vals=[...probes[i],outs[i]];
  for(const v of vals){if(typeof v==='string'&&v.length===1&&cs<6){addc('s',v);cs++} if(typeof v==='number'&&Number.isInteger(v)&&Math.abs(v)<=20&&cn<4){addc('n',v);cn++}
   if(Array.isArray(v)&&v.length===1&&typeof v[0]==='string')addc('s',v[0])}}
 if(t.K)for(const ty in t.K)for(const v of t.K[ty])addc(ty,v);
 return C;
}
function learnTable(t){ if(t._tab)return t._tab; return t._tab=learnTable0(t)}
function learnTable0(t){ // behaviour of the target on every single UTF-16 unit
 const sp=new Map();for(let c=0;c<65536;c++){const ch=String.fromCharCode(c);const r=ask(t,[ch]);if(r.ok&&r.v!==ch)sp.set(ch,r.v)}
 return sp}
function attempt(t,train,libOps,opt){
 const probes=train.filter(a=>ask(t,a).ok), outs=probes.map(a=>ask(t,a).v);
 const params=Object.fromEntries(t.params.map(([n,ty])=>[n,ty]));
 const envs=probes.map(a=>Object.fromEntries(t.params.map(([n],i)=>[n,a[i]])));
 const C=consts(t,probes,outs);
 let ops=CORE.concat(libOps);
 if(t.table){const sp=learnTable(t);ops=ops.concat([['T',['s'],'s',c=>sp.has(c)?sp.get(c):c]]);t._tn=sp.size}
 const opmap=Object.fromEntries(ops.map(o=>[o[0],o[3]]));
 // sample envs for pools
 const mkPool=h=>{
  const e=h.vars.x, universe=[];
  for(const p of probes)for(const v of p){ if(e==='s'&&typeof v==='string'){for(const ch of v)universe.push(ch);} if(Array.isArray(v))for(const x of v)if(typeof x===(e==='n'?'number':'string'))universe.push(x)}
  if(e==='s')for(const a of ALPH)universe.push(a); if(e==='n')for(const x of NEDGE)universe.push(x),universe.push(rint(rng(universe.length),-2,6));
  const uniq=[];const seen=new Set();for(const u of universe){const k=ser(u);if(!seen.has(k)){seen.add(k);uniq.push(u)}}
  if(t.table&&e==='s'){for(const ch of sp0(t)){if(uniq.length<260&&!seen.has(ser(ch))){seen.add(ser(ch));uniq.push(ch)}}}
  const samples=[];const accs=h.vars.a?(h.vars.a==='n'?NEDGE.concat([0,1,2,3]):['','a','ab',' ']):[undefined];
  for(let k=0;k<Math.min(uniq.length,200);k++){const env=Object.assign({},envs[k%envs.length]);env.x=uniq[k];if(h.vars.a)env.a=accs[(k*7)%accs.length];samples.push(env)}
  const key=h.vars.x+'|'+(h.vars.a||'')+'|'+h.r;
  mkPool.c??={};
  if(mkPool.c[key])return mkPool.c[key];
  const vars=Object.assign({},params,h.vars);
  const terms=buildPool({vars,samples,consts:C,ops,maxSize:opt.poolSize,cap:3000,r:h.r});
  const out=terms.map(tm=>({e:tm.e,n:tm.n,fn:lamFn(tm.e,opmap)}));
  mkPool.c[key]=out;return out};
 const r=search({vars:params,envs,consts:C,ops,hofs:HOF,pools:mkPool,maxSize:opt.maxSize,cap:opt.cap,capnb:opt.capnb,ret:t.ret,target:outs,deadline:Date.now()+opt.ms});
 return {r,opmap,ops,nprobe:probes.length};
}
let _sp=new Map();const sp0=t=>t._sp??(t._sp=[...learnTable(t).keys()].slice(0,40));
const HOFMAP=Object.fromEntries(HOF.map(h=>[h.n+(h.lt),h])); // by name+type not needed (names are shared); evaluator uses name only
const HOFN={};for(const h of HOF)HOFN[h.n]=h; // f semantic identical for ln/ls
function runTarget(t,libOps,opt){
 const sets=makeSets(t);let train=sets.train();let repairs=0,wrong1=0,log=[];
 for(;;){
  const {r,opmap,ops}=attempt(t,train,libOps,opt);
  if(!r.found){return {name:t.name,status:'cant',why:r.timeout?'time':r.capped?'cap':'size',repairs,wrong1,nprobe:train.length}}
  const ast=r.found.e;
  const run=(args)=>evalProg(ast,Object.fromEntries(t.params.map(([n],i)=>[n,cp(args[i])])),opmap,HOFN);
  const test=set=>{let n=0;for(const a of set){const o=ask(t,a);if(!o.ok)continue;n++;let got;try{got=run(a)}catch(e){got='EXC'}if(!same(got,o.v))return {fail:a,want:o.v,got,n}}return {n}};
  const ta=test(sets.A);
  if(ta.fail){wrong1++;log.push({prog:show(ast),cex:ta.fail,want:ta.want,got:ta.got});
    if(repairs>=6)return {name:t.name,status:'cant',why:'repairs',repairs,wrong1,lastWrong:show(ast),cex:ser(ta.fail),want:ser(ta.want),got:ser(ta.got)};
    repairs++;train=train.concat([ta.fail]);continue}
  const tb=test(sets.B);
  if(tb.fail)return {name:t.name,status:'WRONG',prog:show(ast),ast,repairs,wrong1,cex:ser(tb.fail),want:ser(tb.want),got:ser(tb.got),size:r.found.n};
  return {_opmap:opmap,name:t.name,status:'built',prog:show(ast),ast,repairs,wrong1,size:r.found.n,checked:ta.n+tb.n,firstWrong:log[0]?log[0].prog+'   (cex '+ser(log[0].cex)+' want '+ser(log[0].want)+' got '+ser(log[0].got)+')':null};
 }
}
// make an op out of a built target
function asOp(t,res,opmap){return ['lib_'+t.name.replace(/[^A-Za-z0-9]/g,'_'),t.params.map(p=>p[1]),t.ret,(...args)=>evalProg(res.ast,Object.fromEntries(t.params.map(([n],i)=>[n,args[i]])),opmap,HOFN)]}
module.exports={rng,G,NEDGE,SEDGE,makeSets,ask,runTarget,asOp,HOFN,CORE,cp};
