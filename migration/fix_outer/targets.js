'use strict';
const T=(name,cls,params,ret,oracle,extra)=>Object.assign({name,cls,params,ret,oracle},extra||{});
const P=(...a)=>a.map((ty,i)=>['p'+i,ty]);
const objOf=(ks,vs)=>{const o={};for(let i=0;i<ks.length;i++)o[ks[i]]=vs[i%Math.max(1,vs.length)];return o};
const KS=['a','b','1','2','10','-1','01','c'];
const keyGen=R=>{const n=Math.floor(R()*5),r=[];for(let i=0;i<n;i++)r.push(KS[Math.floor(R()*KS.length)]);return r};
const sepGen=R=>['a',' ',',','ab'][Math.floor(R()*4)];
const smallN=R=>Math.floor(R()*5);
module.exports=[
 T('String.trim','string',P('s'),'s',s=>s.trim(),{table:true}),
 T('String.trimStart','string',P('s'),'s',s=>s.trimStart(),{table:true}),
 T('String.trimEnd','string',P('s'),'s',s=>s.trimEnd(),{table:true}),
 T('String.includes','string',P('s','s'),'b',(s,t)=>s.includes(t)),
 T('String.startsWith','string',P('s','s'),'b',(s,t)=>s.startsWith(t)),
 T('String.endsWith','string',P('s','s'),'b',(s,t)=>s.endsWith(t)),
 T('String.toUpperCase','string',P('s'),'s',s=>s.toUpperCase(),{table:true}),
 T('String.toLowerCase','string',P('s'),'s',s=>s.toLowerCase(),{table:true}),
 T('String.repeat','string',P('s','n'),'s',(s,n)=>s.repeat(n),{gen:R=>[require('./lib.js').G.s(R),smallN(R)],edges:{1:[0,1,2,3,4]}}),
 T('String.padStart','string',P('s','n'),'s',(s,n)=>s.padStart(n),{gen:R=>[require('./lib.js').G.s(R),Math.floor(R()*9)],edges:{1:[0,1,2,5,8,-1]}}),
 T('String.split','string',P('s','s'),'ls',(s,t)=>s.split(t),{gen:R=>[require('./lib.js').G.s(R),sepGen(R)],edges:{1:['a',' ',',','ab']}}),
 T('Array.join','array',P('ls','s'),'s',(l,t)=>l.join(t),{gen:R=>[require('./lib.js').G.ls(R),sepGen(R)],edges:{1:['','-',', ','a']}}),
 T('String.lastIndexOf','string',P('s','s'),'n',(s,t)=>s.lastIndexOf(t)),
 T('String.at(i)','string',P('s','n'),'s',(s,i)=>s.at(i)===undefined?'':s.at(i),{gen:R=>[require('./lib.js').G.s(R),Math.floor(R()*10)-4],edges:{1:[-1,-2,0,3,9]}}),
 T('Array.includes','array',P('ln','n'),'b',(l,x)=>l.includes(x)),
 T('Array.indexOf','array',P('ln','n'),'n',(l,x)=>l.indexOf(x)),
 T('Array.lastIndexOf','array',P('ln','n'),'n',(l,x)=>l.lastIndexOf(x)),
 T('Array.reverse(copy)','array',P('ln'),'ln',l=>[...l].reverse()),
 T('Array.slice','array',P('ln','n','n'),'ln',(l,i,j)=>l.slice(i,j),{gen:R=>[require('./lib.js').G.ln(R),Math.floor(R()*9)-4,Math.floor(R()*9)-4],edges:{1:[-1,0,1,2,7,-9],2:[-1,0,1,2,7,-9]}}),
 T('Math.max(2)','math',P('n','n'),'n',(a,b)=>Math.max(a,b)),
 T('Math.min(2)','math',P('n','n'),'n',(a,b)=>Math.min(a,b)),
 T('Math.max(...list)','math',P('ln'),'n',l=>Math.max(...l)),
 T('Math.min(...list)','math',P('ln'),'n',l=>Math.min(...l)),
 T('Math.abs','math',P('n'),'n',a=>Math.abs(a)),
 T('Math.sign','math',P('n'),'n',a=>Math.sign(a)),
 T('Math.ceil','math',P('n'),'n',a=>Math.ceil(a)),
 T('Math.trunc','math',P('n'),'n',a=>Math.trunc(a)),
 T('Math.round','math',P('n'),'n',a=>Math.round(a)),
 T('Math.sqrt','math',P('n'),'n',a=>Math.sqrt(a)),
 T('Math.pow','math',P('n','n'),'n',(a,b)=>Math.pow(a,b),{gen:R=>[Math.floor(R()*7)-2,Math.floor(R()*5)],edges:{0:[0,1,2,-2,0.5,NaN,Infinity],1:[0,1,2,3,-1,0.5]}}),
 T('Number.isNaN','number',P('n'),'b',a=>Number.isNaN(a)),
 T('Number.isFinite','number',P('n'),'b',a=>Number.isFinite(a)),
 T('Number.isInteger','number',P('n'),'b',a=>Number.isInteger(a)),
 T('parseInt','number',P('s'),'n',s=>parseInt(s,10),{gen:R=>{const al=['0','1','2','7','9','-','+',' ','a','.','x'];let r='';const n=Math.floor(R()*5);for(let i=0;i<n;i++)r+=al[Math.floor(R()*al.length)];return [r]}}),
 T('String(number)','number',P('n'),'s',a=>String(a),{gen:R=>[Math.floor(R()*21)-10]}),
 T('Object.keys','object',P('ls','ln'),'ls',(ks,vs)=>Object.keys(objOf(ks,vs)),{gen:R=>[keyGen(R),[1,2]],edges:{0:[[],['b','a'],['2','1'],['10','2','a','1'],['a','a'],['-1','1','01']]}}),
 T('Object.values','object',P('ls','ln'),'ln',(ks,vs)=>Object.values(objOf(ks,vs)),{gen:R=>[keyGen(R),[1,2,3,4,5,6,7,8].slice(0,1+Math.floor(R()*5))],edges:{0:[[],['b','a'],['2','1'],['10','2','a','1'],['a','a'],['-1','1','01']]}}),
 T('Object.hasOwn','object',P('ls','s'),'b',(ks,k)=>Object.hasOwn(objOf(ks,[1]),k),{gen:R=>[keyGen(R),KS[Math.floor(R()*KS.length)]],edges:{1:['a','b','1','zz','toString','__proto__','']}}),
];
