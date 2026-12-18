'use strict';
const L=require('./lib.js');const targets=require('./targets.js');const fs=require('fs');
const only=process.argv[2];const res=[];const lib=[];
const opt={maxSize:+(process.env.MAXS||11),poolSize:4,cap:+(process.env.CAP||4000),capnb:+(process.env.CAPNB||250),ms:+(process.env.MS||25000)};
const PART=process.env.PART;let idx=-1;
for(const t of targets){idx++;if(PART!==undefined&&idx%2!==+PART)continue;if(only&&!t.name.includes(only))continue;
 const t0=Date.now();let r;try{r=L.runTarget(t,[],opt)}catch(e){r={name:t.name,status:'ERR',why:String(e.stack).slice(0,300)}}
 r.ms=Date.now()-t0;res.push(r);console.log(r.status.padEnd(6),t.name.padEnd(22),r.prog||r.why||'',r.repairs?`(repairs ${r.repairs})`:'',r.status==='WRONG'||r.status==='cant'&&r.cex?`cex ${r.cex} want ${r.want} got ${r.got}`:'',r.ms+'ms');}
fs.mkdirSync('results',{recursive:true});
fs.writeFileSync('results/lib'+(PART===undefined?'':'_p'+PART)+'.json',JSON.stringify(res.map(r=>{const {_opmap,...x}=r;return x}),null,1));
