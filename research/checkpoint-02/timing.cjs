'use strict';
const base='../../fork_az/guided/proj2/';
const {job,OUT,exit,ser,guard,reseed}=require(base+'box.js');
const L=require(base+'lift.js'), E=require(base+'ireval.js');
const counts={units:0,tests:0,disagree:0,failed:0,examples:[]};
function dec(s){
 const tail=s.slice(1);
 switch(s[0]){
   case 'b':return tail==='true'||tail==='false'?tail==='true':BigInt(tail);
   case 's':return tail;
   case 'N':return null;
   case 'u':return undefined;
   case 'n':return Number(tail);

 }
 throw Error('unsupported')
}
function unit(u){
 const ir=L.liftUnit(u.src);
 let main=ir.main;
 if(main[0]==='v')main=ir.mod.find(it=>it[1]===main[1] && ['fn','val'].includes(it[0]))[2];
 const defs=new Set(ir.mod.filter(it=>['fn','val'].includes(it[0])).map(it=>it[1]));
 let order=0;
 const slots=[];
 function walk(x){
   if(!Array.isArray(x))return x;
   const y=x.map(walk);
   if(y[0]==='call' && y[1][0]==='v' && defs.has(y[1][1]))slots[order++]=y;
   return y;
 }
 ir.main=walk(main);
 return function evaluate(site,branch){
   const slot=slots[site.site],orig=slot.slice(),outputs=[];
   for(const pair of site.pairs.slice(8)){
      slot.splice(0,slot.length,'seq',orig,['k',dec(pair[3+branch])]);
      E.resetSteps();E.setLimit(150000);reseed();
      outputs.push(ser(E.load(ir)(job.inputs[pair[0]]),0,new Set()));
   }
   slot.splice(0,slot.length,...orig);return outputs;
 }
}
const tasks=job.units.map(u=>({site:u.check[0],run:unit(u)}));
const baseResults=tasks.map(t=>t.run(t.site,0));
const results=[];
for(const size of [1,8,32,tasks.length]){
 const local=[],full=[];
 for(let trial=0;trial<7;trial++){
   const active=new Set(Array.from({length:size},(_,i)=>(i+trial*7)%tasks.length));
   const a=performance.now();
   const updated=baseResults.slice();
   for(const k of active)updated[k]=tasks[k].run(tasks[k].site,1);
   const b=performance.now();
   const rebuilt=tasks.map((t,i)=>t.run(t.site,Number(active.has(i))));
   const c=performance.now();
   if(JSON.stringify(rebuilt)!==JSON.stringify(updated))throw Error('cache mismatch');
   local.push(b-a);full.push(c-b);
 }
 const med=arr=>arr.sort((a,b)=>a-b)[3];
 results.push({size,local_ms:med(local),full_ms:med(full)});
}
OUT(JSON.stringify({tasks:tasks.length,comparisons:results,rows:baseResults.flat().length}));exit(0);
