// Classify outer names from the coverage flags (source of the 5 repos is NOT on disk; only flags are).
const d=require('../tsmeasure/cov_all.json');
const has=(f,k)=>f.F.includes(k);
const by={};let tot=0;
for(const f of d){tot++;const r=by[f.repo]??={n:0,outer:0,callouter:0,globalobj:0,math:0,methodcall:0,string:0,array:0,new:0,regex:0,any:0,onlyBuiltinMath:0,outerOrCall:0};
 r.n++;for(const k of ['outer','callouter','globalobj','math','methodcall','string','array','new','regex'])if(has(f,k))r[k]++;
 if(has(f,'outer')||has(f,'callouter')||has(f,'globalobj'))r.any++;
 if(has(f,'outer')||has(f,'callouter'))r.outerOrCall++;}
console.log(JSON.stringify(by,null,0).replace(/\},/g,'},\n'));
let all={n:0,outer:0,callouter:0,globalobj:0,any:0,outerOrCall:0};for(const r of Object.values(by))for(const k in all)all[k]+=r[k];
console.log('ALL',JSON.stringify(all));
// among functions with outer-only (no callouter, no globalobj): constants/types/imports probably
let a=0,b=0,c=0,e=0;for(const f of d){const o=has(f,'outer'),co=has(f,'callouter'),g=has(f,'globalobj');
 if(o&&!co&&!g)a++; if(co&&!g)b++; if(g&&!o&&!co)c++; if(!o&&!co&&!g)e++;}
console.log('outer-only(no call,no global)',a,'| callouter w/o global',b,'| globalobj only',c,'| none of 3',e);
// return type of functions that use outer
const rt={};for(const f of d)if(has(f,'outer')||has(f,'callouter'))rt[f.ret]=(rt[f.ret]||0)+1;console.log('ret kinds of outer users',JSON.stringify(rt));
