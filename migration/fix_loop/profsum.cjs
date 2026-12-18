const fs=require('fs');const f=process.argv[2];const p=JSON.parse(fs.readFileSync(f));
const self=new Map();const dt=p.timeDeltas;const idIdx=new Map();p.nodes.forEach(n=>idIdx.set(n.id,n));
const t=new Map();p.samples.forEach((s,i)=>t.set(s,(t.get(s)||0)+dt[i]));
let tot=0;for(const [id,v] of t){const n=idIdx.get(id);const k=n.callFrame.functionName+' '+n.callFrame.url.split('/').slice(-2).join('/')+':'+n.callFrame.lineNumber;self.set(k,(self.get(k)||0)+v);tot+=v;}
[...self.entries()].sort((a,b)=>b[1]-a[1]).slice(0,25).forEach(([k,v])=>console.log((v/tot*100).toFixed(1)+'%',k));
