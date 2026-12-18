const fs=require("fs");let s=fs.readFileSync("run.ts","utf8");
s=s.replace("import { loadModel }","import { relevance } from './relev.ts';\nimport { loadModel }");
s=s.replace("  const run = { reviewTries: 0 };","  const run = { reviewTries: 0 };\n  let relInfo: any = null;\n  if (conf.relev) { const probe = [...q1, ...rpool.slice(0, 200)].map(a => envOf(pr, a)); relInfo = relevance(pr.params.map(([n, t]: any) => [n, t] as [string, any]), probe, env => oracle(pr.params.map(([n]: any) => env[n]))); }");
s=s.replace("const wish = { ctx: pr.params.map(([n, t]: any) => [n, t] as [string, any]),","const wish = { ctx: pr.params.filter(([n]: any) => !relInfo || relInfo.keep.includes(n)).map(([n, t]: any) => [n, t] as [string, any]),");
s=s.replace("rows: rows.length, extraQ, qHit };","rows: rows.length, extraQ, qHit, nParams: pr.params.length, nKept: relInfo ? relInfo.keep.length : pr.params.length };");
fs.writeFileSync("run.ts",s);
const b=JSON.parse(fs.readFileSync("bench/b3.json","utf8")); console.log(b.length, b.map(x=>x.params.length).join(","));
