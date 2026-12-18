'use strict';
// Usage: node footprint_run.js <out.json> <samples.txt> <repoDir>...
const ts = require('typescript');
const fs = require('fs');
const path = require('path');
const fp = require('./footprint.js');
const K = ts.SyntaxKind;

function listFiles(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name.startsWith('.') || e.name === 'node_modules' || e.name === 'dist' || e.name === 'build') continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (/^(__tests__|tests?|test-d|benchmarks?|examples?|e2e|fixtures?|tmp|docs?|dev|codemods|scripts|tools|playground|__mocks__|mocks?)$/i.test(e.name)) continue;
      listFiles(p, out);
    } else if (/\.(ts|tsx)$/.test(e.name) && !/\.d\.ts$/.test(e.name) &&
      !/\.(test|spec|bench|test-d|tp|gen|generated)\.tsx?$/.test(e.name) &&
      !/^(test|tests|benchmark|bench|setup|vitest\.config|jest\.config)\.tsx?$/.test(e.name)) out.push(p);
  }
  return out;
}

// tiny seeded random generator so the samples can be reproduced
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const rand = rng(12345);

const zeroCnt = () => ({ blocks: 0, stmts: 0, pairs: 0, independent: 0, barrier: 0, dataflow: 0, shared: 0, opaque: 0,
  sharedHeap: 0, sharedGlobal: 0, sharedLocal: 0, commSure: 0, commMaybe: 0, critAll: 0, critInh: 0,
  bwIndependent: 0, bwBarrier: 0, bwDataflow: 0, bwShared: 0, bwOpaque: 0 });
const zeroCoarse = () => ({ units: 0, pairs: 0, independent: 0, shared: 0, opaque: 0, commSure: 0, commMaybe: 0, subs: {} });

const indepSample = []; let indepSeen = 0;
const sharedSample = []; let sharedSeen = 0;
const outFile = process.argv[2], sampleFile = process.argv[3], repos = process.argv.slice(4);
const result = {};
const samples = {};           // label -> reservoir of {text}
const seen = {};
function sample(label, item) {
  seen[label] = (seen[label] || 0) + 1;
  samples[label] = samples[label] || [];
  if (samples[label].length < 12) samples[label].push(item);
  else { const j = Math.floor(rand() * seen[label]); if (j < 12) samples[label][j] = item; }
}
const clip = (s) => s.replace(/\s+/g, ' ').slice(0, 130);

for (const repo of repos) {
  const name = path.basename(repo);
  const R = { files: 0, fnBody: { OPT: zeroCnt(), MID: zeroCnt(), PES: zeroCnt() }, nested: { OPT: zeroCnt(), MID: zeroCnt(), PES: zeroCnt() },
    methods: { OPT: zeroCoarse(), MID: zeroCoarse(), PES: zeroCoarse() }, topFns: { OPT: zeroCoarse(), MID: zeroCoarse(), PES: zeroCoarse() }, vias: {}, opaqueNames: {}, causes: {}, causesBlk: {} };
  for (const f of listFiles(repo)) {
    let text;
    try { text = fs.readFileSync(f, 'utf8'); } catch { continue; }
    const sf = ts.createSourceFile(f, text, ts.ScriptTarget.Latest, true, /\.tsx$/.test(f) ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
    R.files++;
    fp.forEachBlock(sf, (block, ctx, kind) => {
      const res = fp.analyzeBlock([...block.statements], ctx);
      const n = block.statements.length;
      for (const mode of ['OPT', 'MID', 'PES']) {
        const C = (kind === 'fn-body' ? R.fnBody : R.nested)[mode];
        const r = res[mode];
        C.blocks++; C.stmts += n; C.pairs += r.pairs.length;
        for (const key of ['independent', 'barrier', 'dataflow', 'shared', 'opaque', 'sharedHeap', 'sharedGlobal', 'sharedLocal', 'commSure', 'commMaybe']) C[key] += r.cnt[key];
        C.critAll += r.critAll; C.critInh += r.critInh;
        const np = r.pairs.length;
        C.bwIndependent += r.cnt.independent / np; C.bwBarrier += r.cnt.barrier / np; C.bwDataflow += r.cnt.dataflow / np;
        C.bwShared += r.cnt.shared / np; C.bwOpaque += r.cnt.opaque / np;
        if (mode === 'OPT' && kind === 'fn-body') for (const [v, c] of Object.entries(r.vias)) R.vias[v] = (R.vias[v] || 0) + c;
      }
      if (kind === 'fn-body') {
        const indepPairs = res.MID.pairs.filter((p) => p.r.label === 'independent');
        if (indepPairs.length) {
          const pick = indepPairs[Math.floor(rand() * indepPairs.length)];
          indepSeen++;
          const item = { repo: name, file: path.relative(repo, f), line: sf.getLineAndCharacterOfPosition(block.statements[pick.i].getStart(sf)).line + 1,
            a: block.statements[pick.i].getText(sf).replace(/\s+/g, ' ').slice(0, 260), b: block.statements[pick.j].getText(sf).replace(/\s+/g, ' ').slice(0, 260),
            pes: res.PES.pairs.find((q) => q.i === pick.i && q.j === pick.j).r.label,
            opt: res.OPT.pairs.find((q) => q.i === pick.i && q.j === pick.j).r.label };
          if (indepSample.length < 60) indepSample.push(item);
          else { const j = Math.floor(rand() * indepSeen); if (j < 60) indepSample[j] = item; }
        }
        {
          const blkCauses = {}; let blkShared = 0;
          for (const p of res.MID.pairs) {
            if (p.r.label !== 'shared') continue;
            const v = p.r.vias || [];
            const std = ['push','pop','shift','unshift','splice','sort','reverse','fill','copyWithin','set','add','delete','clear'];
            let cause;
            if (v.includes('hook')) cause = 'React hook order';
            else if (v.some((x) => std.includes(x))) cause = 'standard mutator (push/set/add/...)';
            else if (v.some((x) => /^Object\.|^Reflect\./.test(x))) cause = 'Object.assign/defineProperty/...';
            else if (v.includes('super()')) cause = 'super()';
            else if (v.includes('unknown-call')) cause = 'unknown call handed the same object';
            else cause = 'plain assignment to ' + (p.r.sub === 'mutable-local' ? 'a local assigned more than once' : p.r.sub === 'global' ? 'a global' : 'a field');
            R.causes[cause] = (R.causes[cause] || 0) + 1;
            blkCauses[cause] = (blkCauses[cause] || 0) + 1; blkShared++;
          }
          for (const [c, k] of Object.entries(blkCauses)) R.causesBlk[c] = (R.causesBlk[c] || 0) + k / blkShared;
        }
        const shPairs = res.MID.pairs.filter((p) => p.r.label === 'shared');
        if (shPairs.length) {
          const pick = shPairs[Math.floor(rand() * shPairs.length)];
          sharedSeen++;
          const item = { repo: name, file: path.relative(repo, f), line: sf.getLineAndCharacterOfPosition(block.statements[pick.i].getStart(sf)).line + 1,
            a: block.statements[pick.i].getText(sf).replace(/\s+/g, ' ').slice(0, 260), b: block.statements[pick.j].getText(sf).replace(/\s+/g, ' ').slice(0, 260),
            sub: pick.r.sub };
          if (sharedSample.length < 40) sharedSample.push(item);
          else { const j = Math.floor(rand() * sharedSeen); if (j < 40) sharedSample[j] = item; }
        }
        for (const mode of ['OPT', 'MID', 'PES']) for (const p of res[mode].pairs) {
          if (rand() > 0.02) continue; // keep the sample list cheap
          const lab = mode + ':' + p.r.label + (p.r.sub ? ':' + p.r.sub : '') + (p.r.commSure ? ':commSure' : '');
          const pos = sf.getLineAndCharacterOfPosition(block.statements[p.i].getStart(sf)).line + 1;
          sample(lab, { repo: name, file: path.relative(repo, f), line: pos, a: clip(block.statements[p.i].getText(sf)), b: clip(block.statements[p.j].getText(sf)) });
        }
        if (res.fps) for (const fpp of res.fps) if (fpp.opaque) for (const nm of fpp.opaqueNames) R.opaqueNames[nm] = (R.opaqueNames[nm] || 0) + 1;
      }
    });
    // coarse parts
    const coarseCount = (units, bucket) => {
      for (const mode of ['OPT', 'MID', 'PES']) {
        const C = bucket[mode];
        C.units += units.length;
        for (let j = 0; j < units.length; j++) for (let i = 0; i < j; i++) {
          const r = fp.classifyCoarse(units[i], units[j], mode);
          C.pairs++; C[r.label]++;
          if (r.label === 'shared') { C.subs[r.sub] = (C.subs[r.sub] || 0) + 1; if (r.commSure) C.commSure++; else if (r.commAll) C.commMaybe++; }
        }
      }
    };
    (function walk(n) {
      if (n.kind === K.ClassDeclaration || n.kind === K.ClassExpression) {
        const units = [];
        for (const m of n.members) if (m.kind === K.MethodDeclaration && m.body) { try { units.push(fp.unitFootprint(m)); } catch (e) { /* skip odd member */ } }
        if (units.length >= 2) coarseCount(units, R.methods);
      }
      ts.forEachChild(n, walk);
    })(sf);
    const tops = [];
    for (const s of sf.statements) {
      if (s.kind === K.FunctionDeclaration && s.body) tops.push(s);
      else if (s.kind === K.VariableStatement) for (const d of s.declarationList.declarations) {
        const init = d.initializer && (d.initializer.kind === K.ArrowFunction || d.initializer.kind === K.FunctionExpression) ? d.initializer : null;
        if (init && init.body) tops.push(init);
      }
    }
    if (tops.length >= 2) coarseCount(tops.map((t) => fp.unitFootprint(t)), R.topFns);
  }
  result[name] = R;
  console.error('done', name, R.files, 'files');
}
fs.writeFileSync(outFile, JSON.stringify(result, null, 1));
let txt = '';
for (const [label, arr] of Object.entries(samples).sort()) {
  txt += `\n===== ${label}  (${seen[label]} pairs seen, ${arr.length} kept)\n`;
  for (const s of arr) txt += `[${s.repo}] ${s.file}:${s.line}\n   A: ${s.a}\n   B: ${s.b}\n`;
}
fs.writeFileSync(sampleFile, txt);
let t2 = `MID-independent pairs: one random pair from each of ${indepSeen} blocks, ${indepSample.length} kept\n`;
indepSample.forEach((s, k) => { t2 += `\n#${k + 1} [${s.repo}] ${s.file}:${s.line}   (OPT says: ${s.opt}, PES says: ${s.pes})\n   A: ${s.a}\n   B: ${s.b}\n`; });
fs.writeFileSync(sampleFile.replace(/\.txt$/, '_indep.txt'), t2);
let t3 = `MID-shared pairs: one random pair from each of ${sharedSeen} blocks, ${sharedSample.length} kept\n`;
sharedSample.forEach((s, k) => { t3 += `\n#${k + 1} [${s.repo}] ${s.file}:${s.line}   (kind: ${s.sub})\n   A: ${s.a}\n   B: ${s.b}\n`; });
fs.writeFileSync(sampleFile.replace(/\.txt$/, '_shared.txt'), t3);
