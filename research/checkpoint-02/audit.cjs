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
 for(const site of u.check){
   const slot=slots[site.site],orig=slot.slice();
   for(const [idx,old,y,a,b,ya,yb] of site.pairs){
     for(const [v,target] of [[a,ya],[b,yb]]){
       slot.splice(0,slot.length,'seq',orig,['k',dec(v)]);
       E.resetSteps();E.setLimit(150000);reseed();
       let got;
       try{got=ser(E.load(ir)(job.inputs[idx]),0,new Set())}catch{got='!throw'}
       counts.tests++;
       if(got!==target){
         counts.disagree++;
         if(counts.examples.length<2)counts.examples.push([u.id,site.site,idx,got,target]);
       }
     }
   }
   slot.splice(0,slot.length,...orig);
 }
 counts.units++;
}
for(const u of job.units)if(!guard(()=>unit(u),3000))counts.failed++;
OUT(JSON.stringify(counts));exit(0);

