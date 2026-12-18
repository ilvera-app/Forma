'use strict';
// Part 3: real-shaped functions that CALL outer names (globals / library methods / module constants / other repo functions).
// Oracle = the real native code. Builder may only use core + our own rebuilt library pieces (+ module constants as values + earlier built repo functions).
const L=require('./lib.js'),S=require('./synth.js'),fs=require('fs');
const {G}=L;const libTargets=require('./targets.js');
const pre=(R,hints,base)=>{const s=base(R);return R()<0.5?hints[Math.floor(R()*hints.length)]+s:s};
const suf=(R,hints,base)=>{const s=base(R);return R()<0.5?s+hints[Math.floor(R()*hints.length)]:s};
const T=(name,params,ret,oracle,extra)=>Object.assign({name,params,ret,oracle},extra||{});
const P=(...a)=>a.map((ty,i)=>['p'+i,ty]);
const HTTP='http',SL='/',EXT='.ts',HASH='#',DOT='.',COMMA=', ';
const urlGen=R=>[pre(R,[HTTP,SL,HASH,'HTTP'],G.s)];
const N3=R=>[G.n(R),G.n(R),G.n(R)];
const calls=[
 T('capitalize',P('s'),'s',s=>s.charAt(0).toUpperCase()+s.slice(1),{}),
 T('shout',P('s'),'s',s=>s.toUpperCase()+'!',{K:{s:['!']}}),
 T('isHttp',P('s'),'b',s=>s.startsWith(HTTP),{gen:urlGen,K:{s:[HTTP]}}),
 T('hasSlash',P('s'),'b',s=>s.includes(SL),{gen:R=>[suf(R,[SL],G.s)],K:{s:[SL]}}),
 T('isTsFile',P('s'),'b',s=>s.endsWith(EXT),{gen:R=>[suf(R,[EXT,'.js'],G.s)],K:{s:[EXT]}}),
 T('normKey',P('s'),'s',s=>s.toLowerCase(),{}),
 T('isUrlLike',P('s'),'b',s=>s.startsWith(HTTP)||s.startsWith(SL),{gen:urlGen,K:{s:[HTTP,SL]}}),
 T('stripHash',P('s'),'s',s=>s.startsWith(HASH)?s.slice(1):s,{gen:R=>[pre(R,[HASH],G.s)],K:{s:[HASH]}}),
 T('extOf',P('s'),'s',s=>s.slice(s.lastIndexOf(DOT)+1),{gen:R=>[suf(R,['.ts','.a','.'],G.s)],K:{s:[DOT]}}),
 T('hasExt',P('s'),'b',s=>s.lastIndexOf(DOT)>0,{gen:R=>[suf(R,['.ts','.a','.'],G.s)],K:{s:[DOT]}}),
 T('withSlash',P('s'),'s',s=>s.endsWith(SL)?s:s+SL,{gen:R=>[suf(R,[SL],G.s)],K:{s:[SL]}}),
 T('eqIgnoreCase',P('s','s'),'b',(a,b)=>a.toLowerCase()===b.toLowerCase(),{gen:R=>{const a=G.s(R);return [a,R()<0.5?a.toUpperCase():G.s(R)]}}),
 T('containsIgnoreCase',P('s','s'),'b',(a,b)=>a.toLowerCase().includes(b.toLowerCase()),{gen:R=>{const a=G.s(R);return [a,R()<0.5?a.slice(1,3).toUpperCase():G.s(R)]}}),
 T('firstUpper',P('s'),'s',s=>s.charAt(0).toUpperCase(),{}),
 T('padLeft',P('s','n'),'s',(s,n)=>s.padStart(n),{gen:R=>[G.s(R),Math.floor(R()*9)],edges:{1:[0,1,3,8]}}),
 T('repeat2',P('s'),'s',s=>s.repeat(2),{}),
 T('clamp',P('n','n','n'),'n',(x,lo,hi)=>Math.min(Math.max(x,lo),hi),{gen:N3}),
 T('maxAbs',P('n','n'),'n',(a,b)=>Math.max(Math.abs(a),Math.abs(b)),{}),
 T('absDiff',P('n','n'),'n',(a,b)=>Math.abs(a-b),{}),
 T('isValidNum',P('n'),'b',x=>Number.isFinite(x)&&x>=0,{}),
 T('isWhole',P('n'),'b',x=>Number.isInteger(x),{}),
 T('max3',P('n','n','n'),'n',(a,b,c)=>Math.max(a,b,c),{gen:N3}),
 T('min3',P('n','n','n'),'n',(a,b,c)=>Math.min(a,b,c),{gen:N3}),
 T('isNegative',P('n'),'b',x=>Math.sign(x)===-1,{}),
 T('fracPart',P('n'),'n',x=>Math.abs(x-Math.trunc(x)),{}),
 T('halfUp',P('n'),'n',x=>Math.ceil(x/2),{K:{n:[2]}}),
 T('nanToZero',P('n'),'n',x=>Number.isNaN(x)?0:x,{}),
 T('maxIfFinite',P('n','n'),'n',(a,b)=>Number.isFinite(a)?Math.max(a,b):b,{}),
 T('hasZero',P('ln'),'b',l=>l.includes(0),{}),
 T('idxPlus1',P('ln','n'),'n',(l,x)=>l.indexOf(x)+1,{}),
 T('lastOrNeg1',P('ln'),'n',l=>l.length?l[l.length-1]:-1,{}),
 T('maxOrZero',P('ln'),'n',l=>l.length?Math.max(...l):0,{}),
 T('minOrZero',P('ln'),'n',l=>l.length?Math.min(...l):0,{}),
 T('isEmptyList',P('ln'),'b',l=>l.length===0,{}),
 T('firstOfReversed',P('ln'),'n',l=>[...l].reverse().length?[...l].reverse()[0]:-1,{}),
 T('notIncludes',P('ln','n'),'b',(l,x)=>!l.includes(x),{}),
 T('joinComma',P('ls'),'s',l=>l.join(COMMA),{K:{s:[COMMA]}}),
 T('hasKey',P('ls','s'),'b',(ks,k)=>Object.hasOwn(Object.fromEntries(ks.map(x=>[x,1])),k),{gen:R=>[G.ls(R),pre(R,['a','b'],()=>'')],edges:{1:['a','b','Q','x y','']}}),
 T('keyCount',P('ls'),'n',ks=>Object.keys(Object.fromEntries(ks.map(x=>[x,1]))).length,{}),
 T('isLowerHttp',P('s'),'b',s=>s.toLowerCase().startsWith(HTTP),{gen:R=>[pre(R,['HTTP','http','Http'],G.s)],K:{s:[HTTP]},repo:'calls normKey'}),
 T('trimmedLen',P('s'),'n',s=>s.trim().length,{}),
 T('rounded',P('n'),'n',x=>Math.round(x),{}),
];
const opt={maxSize:+(process.env.MAXS||8),poolSize:3,cap:4000,capnb:250,ms:+(process.env.MS||9000)};
// rebuild lib ops from stored ASTs
const stored=[];for(const f of ['results/lib_p0.json','results/lib_p1.json','results/lib.json'])if(fs.existsSync(f))stored.push(...JSON.parse(fs.readFileSync(f)));
const libOps=[];const builtNames=[];
for(const r of stored){if(r.status!=='built')continue;const t=libTargets.find(x=>x.name===r.name);
 const core=S.CORE.slice();if(t.table){const sp=(function(){const m=new Map();for(let c=0;c<65536;c++){const ch=String.fromCharCode(c);const o=t.oracle(ch);if(o!==ch)m.set(ch,o)}return m})();core.push(['T',['s'],'s',c=>sp.has(c)?sp.get(c):c])}
 const opmap=Object.fromEntries(core.map(o=>[o[0],o[3]]));
 libOps.push(L.asOp(t,r,opmap));builtNames.push(r.name)}
console.error('lib pieces:',builtNames.join(', '));
const PART=process.env.PART;const res=[];let idx=-1;let ops=libOps.slice();
for(const t of calls){idx++;if(PART!==undefined&&idx%2!==+PART)continue;
 const t0=Date.now();let r;try{r=L.runTarget(t,ops,opt)}catch(e){r={name:t.name,status:'ERR',why:String(e.stack).slice(0,200)}}
 r.ms=Date.now()-t0;const {_opmap,...rr}=r;res.push(rr);
 if(r.status==='built'&&PART===undefined)ops.push(L.asOp(t,r,r._opmap));
 console.log(r.status.padEnd(6),t.name.padEnd(18),r.prog||r.why||'',r.repairs?`(repairs ${r.repairs})`:'',r.status==='WRONG'||r.status==='cant'&&r.cex?`cex ${r.cex} want ${r.want} got ${r.got}`:'',r.ms+'ms')}
fs.writeFileSync('results/calls'+(PART===undefined?'':'_p'+PART)+'.json',JSON.stringify(res,null,1));
