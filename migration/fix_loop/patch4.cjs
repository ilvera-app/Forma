const fs=require("fs");let s=fs.readFileSync("cutbox.ts","utf8");
s=s.replace("    kUsed = Math.max(kUsed, r.k); built.set","    if (JSON.stringify(r.e).includes('__x')) { stat.foreign++; return { e: null, cant: 'box used a foreign variable (not composable)', checks, looks, maxDepth, k: kUsed }; }\n    kUsed = Math.max(kUsed, r.k); built.set");
fs.writeFileSync("cutbox.ts",s);
let t=fs.readFileSync("cutrun2.ts","utf8"); t=t.replace("{ inputs: 0, kept: 0, boxes: 0 }","{ inputs: 0, kept: 0, boxes: 0, foreign: 0 }"); fs.writeFileSync("cutrun2.ts",t);
