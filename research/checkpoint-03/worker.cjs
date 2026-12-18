'use strict';
const base='../../fork_az/guided/proj2/';
const {job,OUT,exit,reseed,guard}=require(base+'box.js');
const E=require(base+'ireval.js'),L=require(base+'lift.js');
function run(u){
 const ir=L.liftUnit(u.src);
 function evaluate(x){
   E.resetSteps();E.setLimit(80000);reseed();
   try{
     const y=E.load(ir)(x);
     if(job.mode==='math')return typeof y==='number' && Number.isFinite(y)?(Object.is(y,-0)?'-0':y):null;
     return typeof y==='string' && y.length<=190?y:null;
   } catch(e){return null}
 }
 const vals=[];
 for(const x of (u.inputs||job.inputs)){
    const y=x===null?null:evaluate(x);
    vals.push(y);
    if(job.mode==='math' && vals.length<=16 && y===null)return;
    if(job.mode==='math' && vals.length===16 && new Set(vals).size<4)return;
 }
 return vals;
}
const results={};let fail=0;
for(const u of job.units){
 if(!guard(()=>{const v=run(u); if(v)results[u.id]=v},1000))fail++;
}
OUT(JSON.stringify({results,fail}));exit(0);
