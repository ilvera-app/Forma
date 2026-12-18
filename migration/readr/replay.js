'use strict';
// REPLAY CHECKER: wish file + ANY candidate (TypeScript file/folder, or Python file) -> bit-exact mismatches.
// Usage: node replay.js WISH.json CANDIDATE(.ts | folder | .py) [--quiet] [--only fnA,fnB]
// Exit code 0 = no mismatch and every function found; 1 otherwise.
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const { Sandbox, moduleFiles } = require('./sandbox.js');
const { canonText } = require('./codec.js');
const PY = process.env.PYTHON || path.join(process.env.LOCALAPPDATA || '', 'Programs', 'Python', 'Python312', 'python.exe');

function candidateOutcomes(wish, cand, only) {
  const fns = wish.functions.filter(f => !only || only.includes(f.name));
  if (/\.py$/.test(cand)) {
    const tmp = path.join(require('os').tmpdir(), 'readr_sel_' + process.pid + '.json');
    fs.writeFileSync(tmp, JSON.stringify({ functions: fns, values: (wish.values || []).map(v => ({ name: v.name, type: v.value })) }));
    const r = cp.spawnSync(PY, ['-I', path.join(__dirname, 'py_replay.py'), tmp, path.resolve(cand)], { maxBuffer: 1 << 30, encoding: 'utf8', timeout: 600000 });
    fs.unlinkSync(tmp);
    if (r.status !== 0) throw new Error('python driver failed: ' + (r.stderr || '').slice(-2000));
    const res = JSON.parse(r.stdout);
    return { fn: res.functions, values: res.values };
  }
  const mod = moduleFiles(cand);
  const sb = new Sandbox(mod);
  const exp = sb.loadExports();
  const values = (wish.values || []).map(v => exp.has(v.name) ? { got: sb.encodeValue(exp.get(v.name).value) } : { missing: 'no exported value ' + v.name });
  const fn = fns.map(f => {
    if (sb.loadError) return { missing: sb.loadError };
    const e = exp.get(f.name);
    if (!e || typeof e.value !== 'function') return { missing: 'no exported function ' + f.name };
    const isVoid = f.returns.t === 'void';
    const outs = sb.callMany(e.value, f.cases.map(c => JSON.stringify(c.in)), isVoid, true);
    const hits = sb.hits(); sb.clearHits();
    return { outs, hits };
  });
  return { fn, values };
}

function replay(wish, cand, opt = {}) {
  const fns = wish.functions.filter(f => !opt.only || opt.only.includes(f.name));
  const all = candidateOutcomes(wish, cand, opt.only); const res = all.fn;
  const report = { cases: 0, mismatches: 0, missing: 0, per: [] };
  fns.forEach((f, i) => {
    const r = res[i];
    if (r.missing) { report.missing++; report.per.push({ name: f.name, missing: r.missing }); return; }
    let bad = 0; const examples = [];
    f.cases.forEach((c, k) => {
      report.cases++;
      const want = canonText(c.out), got = canonText(r.outs[k]);
      if (want !== got) { bad++; if (examples.length < 3) examples.push({ in: c.in, want: c.out, got: r.outs[k] }); }
    });
    report.mismatches += bad;
    report.per.push({ name: f.name, cases: f.cases.length, mismatches: bad, examples, outside: r.hits && r.hits.length ? r.hits : undefined });
  });
  if (!opt.only) (wish.values || []).forEach((v, i) => {
    const g = all.values[i]; report.cases++;
    if (g.missing) { report.missing++; report.per.push({ name: v.name, missing: g.missing }); return; }
    const bad = canonText(g.got) !== canonText(v.value) ? 1 : 0; report.mismatches += bad;
    report.per.push({ name: v.name + ' (value)', cases: 1, mismatches: bad, examples: bad ? [{ in: [], want: { ret: v.value }, got: { ret: g.got } }] : [] });
  });
  return report;
}

if (require.main === module) {
  const a = process.argv.slice(2);
  const quiet = a.includes('--quiet');
  const oi = a.indexOf('--only'); const only = oi >= 0 ? a[oi + 1].split(',') : null;
  const pos = a.filter((x, i) => !x.startsWith('--') && !(oi >= 0 && i === oi + 1));
  const wish = JSON.parse(fs.readFileSync(pos[0], 'utf8'));
  const rep = replay(wish, pos[1], { only });
  const { txt, outTxt } = require('./show.js');
  for (const p of rep.per) {
    if (p.missing) { console.log('  MISSING ' + p.name + ': ' + p.missing); continue; }
    if (!quiet || p.mismatches) console.log('  ' + p.name + ': ' + p.mismatches + ' mismatches of ' + p.cases);
    for (const e of p.examples) console.log('     in ' + e.in.map(txt).join(', ').slice(0, 100) + '\n       want ' + outTxt(e.want).slice(0, 100) + '\n       got  ' + (e.got.missing || e.got.hang ? JSON.stringify(e.got) : e.got.harness_error ? 'harness error ' + e.got.harness_error : outTxt(e.got)).slice(0, 100));
  }
  console.log(`REPLAY ${pos[0]} vs ${pos[1]}: cases ${rep.cases}, mismatches ${rep.mismatches}, missing functions ${rep.missing}`);
  process.exit(rep.mismatches || rep.missing ? 1 : 0);
}
module.exports = { replay };
