const fs=require("fs");let s=fs.readFileSync("run.ts","utf8");
s=s.replace("import { loadModel }","import { inlineLets, regionTree, resetBoxIds, allBoxes } from '../toyworld/cut1/cut.ts';\nimport { buildBoxesRel } from './cutbox.ts';\nimport { loadModel }");
s=s.replace("    const r = gen.build(wish, KS, BUDGET, MS);","    if (!tree) { resetBoxIds(); const ib = inlineLets(pr.body); const ctxT: any = {}; pr.params.forEach(([n, t]: any) => ctxT[n] = t); tree = regionTree(ib, Number(process.env.RS ?? 6), ctxT); }\n    const probeEnvs = [...q1, ...rpool.slice(0, 120)].map(a => envOf(pr, a));\n    const cr = buildBoxesRel(gen, pr.params as any, tree, rows.map(a => envOf(pr, a)), probeEnvs, KS, BUDGET - checks, MS, !!conf.relev, bstat); const r: any = { e: cr.e, k: cr.k }; gen.cant = cr.cant; gen.checks = cr.checks; gen.looks = cr.looks; gen.maxDepth = cr.maxDepth;");
s=s.replace("  let relInfo: any = null;","  let relInfo: any = null; let tree: any = null; const bstat = { inputs: 0, kept: 0, boxes: 0 };");
s=s.replace("nKept: relInfo","bstat, nBoxes: tree ? allBoxes(tree).length : 0, nKept: relInfo");
s=s.replace("if (conf.relev) { const probe","if (false) { const probe");
s=s.replace("!relInfo || relInfo.keep.includes(n)","true");
s=s.replace("results/${NAME}${TAGX}","results/cb_${NAME}${TAGX}");
fs.writeFileSync("cutrun2.ts",s);
