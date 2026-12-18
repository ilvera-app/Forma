'use strict';
// Front-end speed reference: parse-only throughput of three real parsers on the real corpus.
const ts = require('typescript');
const fs = require('fs');
const path = require('path');
const oxc = require('oxc-parser');
const swc = require('@swc/core');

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
const files = [];
for (const r of ['date-fns', 'ky', 'swr', 'trpc', 'zod']) listFiles('../repos/' + r, files);
const srcs = files.map(f => ({ f, t: fs.readFileSync(f, 'utf8') }));
const lines = srcs.reduce((a, s) => a + s.t.split('\n').length, 0);
const bytes = srcs.reduce((a, s) => a + s.t.length, 0);
console.log(`files ${files.length}, lines ${lines}, chars ${bytes}`);

function time(label, fn, reps = 3) {
  const ts_ = [];
  let bad = 0;
  for (let i = 0; i < reps; i++) { const t0 = process.hrtime.bigint(); bad = fn(); ts_.push(Number(process.hrtime.bigint() - t0) / 1e9); }
  const best = Math.min(...ts_);
  console.log(`${label.padEnd(10)} first ${ts_[0].toFixed(3)}s  best ${best.toFixed(3)}s  => ${Math.round(lines / best).toLocaleString()} lines/s, ${(bytes / best / 1e6).toFixed(1)} MB/s  (parse errors: ${bad})`);
  return best;
}
const tTsc = time('tsc', () => { let bad = 0; for (const s of srcs) { const sf = ts.createSourceFile(s.f, s.t, ts.ScriptTarget.ES2022, false, /\.tsx$/.test(s.f) ? ts.ScriptKind.TSX : ts.ScriptKind.TS); if (sf.parseDiagnostics && sf.parseDiagnostics.length) bad++; } return bad; });
const tOxc = time('oxc', () => { let bad = 0; for (const s of srcs) { const r = oxc.parseSync(s.f, s.t); if (r.errors && r.errors.length) bad++; } return bad; });
const tSwc = time('swc', () => { let bad = 0; for (const s of srcs) { try { swc.parseSync(s.t, { syntax: 'typescript', tsx: /\.tsx$/.test(s.f), target: 'es2022' }); } catch (e) { bad++; } } return bad; });

// LLM baseline: rewriting the same code needs about as many output tokens as the input has.
const tokens = bytes / 4;
console.log(`\nLLM baseline for writing ${Math.round(tokens).toLocaleString()} tokens (chars/4):`);
for (const rate of [30, 100, 300]) {
  const sec = tokens / rate;
  console.log(`  at ${String(rate).padStart(3)} tokens/s: ${sec.toFixed(0)} s (${(sec / 3600).toFixed(2)} h)`
    + `  | ratio vs tsc parse ${(sec / tTsc).toFixed(0)}x, oxc ${(sec / tOxc).toFixed(0)}x, swc ${(sec / tSwc).toFixed(0)}x`);
}
