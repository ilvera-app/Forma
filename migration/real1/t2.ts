import { judgeEdges } from './tw/core1_fix/edges_judge.ts';
import { judge3Edges } from './tw/core1_fix2/judge3.ts';
for (const k of [1,2,3]) { const pr:any={params:Array.from({length:k},(_,i)=>['p'+i,'num']),ret:'bool',body:['lit',0]}; const a=judgeEdges(pr), b=judge3Edges(pr); console.log(k,a.length,b.length, a.every((x:any)=>x.length===k), b.every((x:any)=>x.length===k)); }
