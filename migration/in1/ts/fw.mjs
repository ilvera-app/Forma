// in1 framework: facts, seeded fuzz, violations
import {createRequire} from 'module';
export const R=createRequire((process.env.FORMA_MIGRATION_ROOT + '/rb1/deps/node_modules/x.js'));
export const B=(process.env.FORMA_MIGRATION_ROOT + '/rb1/repos/');
export const P=(lib,f)=>B+lib+'/package/'+f;
export const imp=(lib,f)=>import('file:///'+P(lib,f));
export function rng(seed){let a=seed>>>0;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export const ri=(r,lo,hi)=>lo+Math.floor(r()*(hi-lo+1));
export const pick=(r,a)=>a[Math.floor(r()*a.length)];
export function rstr(r,alpha,max=8){let n=ri(r,0,max),s='';for(let i=0;i<n;i++)s+=pick(r,alpha);return s}
export const ASCII=[...' \t\n\r!"#$%&\'()*+,-./0123456789:;<=>?@ABCXYZ[\]^_`abcxyz{|}~'];
export const UNI=[...ASCII,'é','ß','\u200b','\u2028','\u00a0','\ud83d\ude00','\ud83d','\ude00','\u0000','\u1234','\uffff'];
export const FACTS=[], VIOL=[];
export function fact(o){FACTS.push(o)}   // {lib,fn,id,text,source,conf,domain,run:(r)=>[{input,output,why,inDomain}]}
export const safe=(f)=>{try{return {v:f()}}catch(e){return {e:String(e&&e.message||e).slice(0,120),ename:e&&e.name}}};
export const show=(x)=>{try{return JSON.stringify(x,(k,v)=>typeof v==='bigint'?v+'n':v===undefined?'__undef__':(typeof v==='number'&&!isFinite(v))?String(v):v)}catch{return String(x)}};
const canon=(x)=>Array.isArray(x)?x.map(canon):(x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x);
export const eq=(a,b)=>show(canon(a))===show(canon(b));
export async function runAll(N=400,seed=12345){
  const out=[];
  for(const f of FACTS){
    const r=rng(seed+f.id.length*7919);
    let viol=[],trials=0;
    try{ const res=await f.run(r,N); viol=res.viol; trials=res.trials; }catch(e){ viol=[{input:'(harness)',output:String(e).slice(0,100),why:'fact runner crashed',inDomain:false,harness:true}]; }
    out.push({lib:f.lib,fn:f.fn,id:f.id,text:f.text,source:f.source,conf:f.conf,domain:f.domain,trials,nViol:viol.length,viol:viol.slice(0,6)});
  }
  return out;
}
// helper: run a generator/check pair
export function loop(N,gen,chk,dedup=true){const viol=[];const seen=new Set();let t=0;
  for(let i=0;i<N;i++){const inp=gen(i);t++;let v;try{v=chk(inp)}catch(e){v={why:'checker threw '+String(e).slice(0,80),output:String(e).slice(0,80)}}
   if(v){const k=v.why;if(!dedup||!seen.has(k)||viol.length<3){seen.add(k);viol.push({input:show(inp),...v})}}}
  return {viol,trials:t}}
