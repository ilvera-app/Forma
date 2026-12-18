// run each library's OWN test files with a tape shim / mock test object; report pass/fail per assertion
import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const lib=process.argv[2];const B=(process.env.FORMA_MIGRATION_ROOT + '/rb1/repos/')+lib+'/package/';
const req=createRequire(B+'x.js');
global.__TAPE={queue:[],results:[]};
const tape=req('tape');
const files=[];
const td=B+(lib==='ngeohash'?'tests':'test');
for(const f of fs.readdirSync(td))if(f.endsWith('.js'))files.push(path.join(td,f));
const out={lib,files:files.length,assertions:0,failed:[]};
if(lib==='ngeohash'){
  const m=req(files[0]);
  for(const k of Object.keys(m)){const rs=[];let done=false;const t={};
    const rec=(ok,msg,ex)=>rs.push({ok,msg,ex});
    t.equal=(a,b,m)=>rec(a==b,m||k,`got ${JSON.stringify(a)} want ${JSON.stringify(b)}`);t.ok=(v,m)=>rec(!!v,m||k,String(v));t.throws=(f,m)=>{let th=0;try{f()}catch{th=1}rec(th,m||k,'no throw')};t.notEqual=(a,b,m)=>rec(a!=b,m||k,'');t.deepEqual=(a,b,m)=>rec(JSON.stringify(a)===JSON.stringify(b),m||k,`got ${JSON.stringify(a)} want ${JSON.stringify(b)}`);t.done=()=>{done=true};t.strictEqual=t.equal;t.fail=(m)=>rec(false,m||k,'fail');
    try{m[k](t)}catch(e){rs.push({ok:false,msg:k,ex:'threw '+String(e).slice(0,150)})}
    for(const r of rs){out.assertions++;if(!r.ok)out.failed.push({test:k,msg:r.msg,extra:r.ex})}}
} else {
  for(const f of files){try{req(f)}catch(e){out.failed.push({test:f,msg:'load error',extra:String(e).slice(0,200)})}}
  await tape.__run();
  for(const r of global.__TAPE.results){out.assertions++;if(!r.ok)out.failed.push(r)}
}
console.log(JSON.stringify(out));
