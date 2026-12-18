'use strict';
// Behaviour-only synthesizer. The oracle (native JS function) is only ever CALLED, never read or copied.
// Own pieces: core ops below (JS operators + char-level primitives), loops (findIdx, fold ...), rebuilt library pieces.
const ser=v=>typeof v==='number'?(Object.is(v,-0)?'n-0':'n'+v):typeof v==='string'?'s'+JSON.stringify(v):typeof v==='boolean'?(v?'T':'F'):Array.isArray(v)?'['+v.map(ser).join(',')+']':v===undefined?'u':'?'+String(v);
const same=(a,b)=>ser(a)===ser(b);
const el=t=>t==='ln'?'n':'s';
const CORE=[
 ['add',['n','n'],'n',(a,b)=>a+b],['sub',['n','n'],'n',(a,b)=>a-b],['mul',['n','n'],'n',(a,b)=>a*b],['div',['n','n'],'n',(a,b)=>a/b],
 ['neg',['n'],'n',a=>-a],['floor',['n'],'n',a=>Math.floor(a)],
 ['lt',['n','n'],'b',(a,b)=>a<b],['le',['n','n'],'b',(a,b)=>a<=b],['eqn',['n','n'],'b',(a,b)=>a===b],
 ['lts',['s','s'],'b',(a,b)=>a<b],['eqs',['s','s'],'b',(a,b)=>a===b],
 ['not',['b'],'b',a=>!a],['and',['b','b'],'b',(a,b)=>a&&b],['or',['b','b'],'b',(a,b)=>a||b],
 ['ifn',['b','n','n'],'n',(c,a,b)=>c?a:b],['ifs',['b','s','s'],'s',(c,a,b)=>c?a:b],
 ['cat',['s','s'],'s',(a,b)=>a+b],['slice',['s','n','n'],'s',(s,i,j)=>s.slice(i,j)],['slen',['s'],'n',s=>s.length],
 ['sat',['s','n'],'s',(s,i)=>s.charAt(i)],['sindex',['s','s'],'n',(s,t)=>s.indexOf(t)],
 ['ccode',['s'],'n',s=>s.length?s.charCodeAt(0):NaN],['fcode',['n'],'s',n=>String.fromCharCode(n)],
 ['chars',['s'],'ls',s=>{const r=[];for(let i=0;i<s.length;i++)r.push(s[i]);return r}],['join0',['ls'],'s',l=>{let r='';for(const x of l)r+=x;return r}],
 ['llenn',['ln'],'n',l=>l.length],['llens',['ls'],'n',l=>l.length],
 ['lgetn',['ln','n','n'],'n',(l,i,d)=>(Number.isInteger(i)&&i>=0&&i<l.length)?l[i]:d],['lgets',['ls','n','s'],'s',(l,i,d)=>(Number.isInteger(i)&&i>=0&&i<l.length)?l[i]:d],
 ['lcatn',['ln','ln'],'ln',(a,b)=>a.concat(b)],['lcats',['ls','ls'],'ls',(a,b)=>a.concat(b)],
 ['singn',['n'],'ln',x=>[x]],['sings',['s'],'ls',x=>[x]],
];
const HOF=[];
for(const lt of ['ln','ls']){const e=el(lt);
 HOF.push({n:'findIdx',lt,vars:{x:e},r:'b',ret:'n',f:(l,p)=>{for(let i=0;i<l.length;i++)if(p(l[i]))return i;return -1}});
 HOF.push({n:'findLastIdx',lt,vars:{x:e},r:'b',ret:'n',f:(l,p)=>{for(let i=l.length-1;i>=0;i--)if(p(l[i]))return i;return -1}});
 HOF.push({n:'count',lt,vars:{x:e},r:'b',ret:'n',f:(l,p)=>{let c=0;for(const x of l)if(p(x))c++;return c}});
 HOF.push({n:'any',lt,vars:{x:e},r:'b',ret:'b',f:(l,p)=>{for(const x of l)if(p(x))return true;return false}});
 HOF.push({n:'all',lt,vars:{x:e},r:'b',ret:'b',f:(l,p)=>{for(const x of l)if(!p(x))return false;return true}});
 HOF.push({n:'filter',lt,vars:{x:e},r:'b',ret:lt,f:(l,p)=>{const r=[];for(const x of l)if(p(x))r.push(x);return r}});
 HOF.push({n:'dropWhile',lt,vars:{x:e},r:'b',ret:lt,f:(l,p)=>{let i=0;while(i<l.length&&p(l[i]))i++;return l.slice(i)}});
 HOF.push({n:'dropLastWhile',lt,vars:{x:e},r:'b',ret:lt,f:(l,p)=>{let i=l.length;while(i>0&&p(l[i-1]))i--;return l.slice(0,i)}});
 HOF.push({n:'takeWhile',lt,vars:{x:e},r:'b',ret:lt,f:(l,p)=>{let i=0;while(i<l.length&&p(l[i]))i++;return l.slice(0,i)}});
 for(const r of ['n','s'])HOF.push({n:'map',lt,vars:{x:e},r,ret:'l'+r,f:(l,p)=>{const o=[];for(const x of l)o.push(p(x));return o}});
 for(const r of ['n','s'])HOF.push({n:'fold',lt,vars:{a:r,x:e},r,ret:r,init:true,f:(l,p,i0)=>{let a=i0;for(const x of l)a=p(a,x);return a}});
}
function search(o){try{return search0(o)}catch(e){if(e.message=='TIMEOUT')return {found:null,capped:false,tested:-1,timeout:true};throw e}}
function search0(o){
 // o: vars, envs, consts, ops, hofs, pools(h)->[{e,n,fn}], maxSize, cap, ret, target
 const N=o.envs.length, T={}, seen=new Set(); let capped=false, tested=0, found=null, ctr=0;
 const bt=(t,s)=>((T[t]??={})[s]??=[]);
 const check=tm=>{ if(tm.t!==o.ret)return false; for(let i=0;i<N;i++)if(!same(tm.v[i],o.target[i]))return false; found=tm;return true};
 const add=(t,s,ast,v)=>{const k=t+'|'+v.map(ser).join('~');if(seen.has(k))return false;seen.add(k);
   const tm={t,n:s,e:ast,v};if(t===o.ret&&check(tm))return true;if(bt(t,s).length>=(t==='n'||t==='b'?(o.capnb||o.cap):o.cap)){capped=true;return false}bt(t,s).push(tm);tested++;return false};
 const res=()=>{if(process.env.DBG){const o2={};for(const t in T){o2[t]=Object.entries(T[t]).map(([k,v])=>k+':'+v.length).join(' ')}console.error(JSON.stringify(o2))}return {found,capped,tested}};
 for(const [name,t] of Object.entries(o.vars))if(add(t,1,['v',name],o.envs.map(e=>e[name])))return res();
 for(const t of Object.keys(o.consts))for(const c of o.consts[t])if(add(t,1,['c',c],o.envs.map(()=>c)))return res();
 for(let size=2;size<=o.maxSize;size++){
  for(const op of o.ops){const [name,ats,rt,fn]=op,k=ats.length;
   const rec=(idx,rem,args)=>{
     if(idx===k){ if(rem!==0)return false;
        if((++ctr&2047)===0&&Date.now()>o.deadline)throw new Error('TIMEOUT');
        const v=new Array(N);for(let i=0;i<N;i++){let r;try{r=fn(...args.map(x=>x.v[i]))}catch(e){return false}v[i]=r}
        return add(rt,size,[name,...args.map(x=>x.e)],v)};
     const left=k-idx-1;
     for(let s=1;s<=rem-left;s++){const lst=T[ats[idx]]?.[s];if(!lst)continue;
       for(const tm of lst){args.push(tm);const r=rec(idx+1,rem-s,args);args.pop();if(r)return true}}
     return false};
   if(rec(0,size-1,[]))return res();
  }
  for(const h of (o.hofs||[])){
   const pool=o.pools(h); if(!pool||!pool.length)continue;
   for(const [sls,lst] of Object.entries(T[h.lt]||{})){const sl=+sls;
    for(const lm of lst){
     for(const b of pool){ const rem=size-1-sl-b.n; if(rem<0)continue; const fb=b.fn;
       if(h.init){ if(rem<1)continue;
         for(const im of (T[h.r]?.[rem]||[])){
           if((++ctr&255)===0&&Date.now()>o.deadline)throw new Error('TIMEOUT');
           const v=new Array(N);let ok=true;
           for(let i=0;i<N;i++){try{v[i]=h.f(lm.v[i],(a,x)=>fb(o.envs[i],x,a),im.v[i])}catch(e){ok=false;break}}
           if(ok&&add(h.ret,size,[h.n,lm.e,im.e,b.e],v))return res()}
       } else { if(rem!==0)continue;
         if((++ctr&255)===0&&Date.now()>o.deadline)throw new Error('TIMEOUT');
         const v=new Array(N);let ok=true;
         for(let i=0;i<N;i++){try{v[i]=h.f(lm.v[i],x=>fb(o.envs[i],x))}catch(e){ok=false;break}}
         if(ok&&add(h.ret,size,[h.n,lm.e,b.e],v))return res()}
     }}}
  }
 }
 return res();
}
// pool of lambda bodies: enumerate terms over vars (x[,a]) plus scalar params, evaluated on sample envs
function lamFn(ast,opmap){const K=[];const src=(function js(a){ if(a[0]==='v')return (a[1]==='x'||a[1]==='a')?a[1]:'E['+JSON.stringify(a[1])+']';
   if(a[0]==='c'){K.push(a[1]);return 'K['+(K.length-1)+']'}
   return 'O['+JSON.stringify(a[0])+']('+a.slice(1).map(js).join(',')+')'})(ast);
 const f=new Function('O','K','E','x','a','return '+src);return (E,x,a)=>f(opmap,K,E,x,a)}
function buildPool(spec){ // spec: vars(incl x,a), samples[] envs, consts, ops, maxSize, cap, rettype
 const N=spec.samples.length,T={},seen=new Set(),out=[];
 const bt=(t,s)=>((T[t]??={})[s]??=[]);
 const add=(t,s,ast,v)=>{const k=t+'|'+v.map(ser).join('~');if(seen.has(k))return;seen.add(k);const tm={t,n:s,e:ast,v};
   if(bt(t,s).length>=spec.cap)return;bt(t,s).push(tm);if(t===spec.r)out.push(tm)};
 for(const [name,t] of Object.entries(spec.vars))add(t,1,['v',name],spec.samples.map(e=>e[name]));
 for(const t of Object.keys(spec.consts))for(const c of spec.consts[t])add(t,1,['c',c],spec.samples.map(()=>c));
 for(let size=2;size<=spec.maxSize;size++)for(const op of spec.ops){const [name,ats,rt,fn]=op,k=ats.length;
   const rec=(idx,rem,args)=>{ if(idx===k){ if(rem!==0)return;
        const v=new Array(N);for(let i=0;i<N;i++){let r;try{r=fn(...args.map(x=>x.v[i]))}catch(e){return}v[i]=r}
        add(rt,size,[name,...args.map(x=>x.e)],v);return}
     const left=k-idx-1;for(let s=1;s<=rem-left;s++){const lst=T[ats[idx]]?.[s];if(!lst)continue;for(const tm of lst){args.push(tm);rec(idx+1,rem-s,args);args.pop()}}};
   rec(0,size-1,[])}
 return out;
}
// full evaluator of a program over named args using only own ops/HOFs
function evalProg(ast,env,opmap,hofmap){
 const ev=(a,sc)=>{ if(a[0]==='v')return a[1] in sc?sc[a[1]]:env[a[1]];
  if(a[0]==='c')return a[1];
  const h=hofmap[a[0]]; if(h){const lt=ev(a[1],sc);
    if(h.init){const i0=ev(a[2],sc),b=a[3];return h.f(lt,(acc,x)=>ev(b,{...sc,a:acc,x}),i0)}
    const b=a[2];return h.f(lt,x=>ev(b,{...sc,x}))}
  return opmap[a[0]](...a.slice(1).map(c=>ev(c,sc)))};
 return ev(ast,{});
}
function show(a){ if(a[0]==='v')return a[1]; if(a[0]==='c'){const c=a[1];return typeof c==='string'?JSON.stringify(c):Object.is(c,-0)?'-0':String(c)}
 return a[0]+'('+a.slice(1).map(show).join(', ')+')'}
module.exports={ser,same,CORE,HOF,search,lamFn,buildPool,evalProg,show,el};
