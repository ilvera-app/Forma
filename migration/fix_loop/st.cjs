const fs=require("fs");for(const f of process.argv.slice(2)){const r=fs.readFileSync(f,"utf8").split("\n").filter(x=>x.trim()).map(JSON.parse);
let i=0,k=0,b=0;for(const x of r){if(x.bstat){i+=x.bstat.inputs;k+=x.bstat.kept;b+=x.bstat.boxes}}
console.log(f,"built",r.filter(x=>x.built).length,"right",r.filter(x=>x.right).length,"WRONG",r.filter(x=>x.built&&!x.right).length,"box-builds",b,"inputs",i,"kept",k,"ms",Math.round(r.reduce((a,x)=>a+x.ms,0)/r.length),"checks",r.reduce((a,x)=>a+x.checks,0))}
