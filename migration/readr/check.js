'use strict';
// FINAL RUN: checks every pass line of PASS_LINES.md. Usage: node check.js  (from readr/, after sourcing env.sh)
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const { readModule } = require('./read.js');
const { replay } = require('./replay.js');
const { analyzeModule } = require('./analyze.js');
const { moduleFiles } = require('./sandbox.js');
const { codec } = require('./codec.js');

const T0 = Date.now();
const OUT = path.join(__dirname, 'out');
fs.mkdirSync(OUT, { recursive: true });
const TESTS = path.join(__dirname, 'tests');
const mods = fs.readdirSync(TESTS).filter(n => /^(t|m|r)\d\d_/.test(n)).sort();
const EXPECT = JSON.parse(fs.readFileSync(path.join(TESTS, 'EXPECT.json'), 'utf8')).must_refuse;
const lines = {};
const say = s => console.log(s);
const base = n => n.replace(/\.ts$/, '');

// ---- read every module twice
let p1bad = [], p2bad = [], p3bad = [], p4cases = 0, p4bad = 0, p5bad = [];
let nFun = 0, nCases = 0, nCant = 0, refusedOK = 0, mustRefuse = 0;
for (const m of mods) {
  const mp = path.join('tests', m);
  const w = readModule(mp);
  const text = JSON.stringify(w);
  fs.writeFileSync(path.join(OUT, base(m) + '.wish.json'), text);
  const text2 = JSON.stringify(readModule(mp));
  if (text2 !== text) p5bad.push(m);
  // P1: every exported function is recorded or refused with a reason
  const A = analyzeModule(moduleFiles(mp));
  const exported = A.results.filter(r => r.kind === 'function' || r.kind === 'class').map(r => r.name);
  const rec = new Set(w.functions.map(f => f.name)), cant = new Map(w.cant.map(c => [c.name, c.reason]));
  for (const n of exported) if (!rec.has(n) && !(cant.has(n) && cant.get(n))) p1bad.push(m + ':' + n);
  // P2 / P3
  const must = EXPECT[m] || [];
  for (const n of exported) {
    if (must.includes(n)) { mustRefuse++; if (rec.has(n)) p2bad.push(m + ':' + n); else refusedOK++; }
    else if (!rec.has(n)) p3bad.push(m + ':' + n + ' (' + cant.get(n) + ')');
  }
  for (const c of w.cant) say(`   refused ${m}:${c.name}: ${c.reason}${c.found_by ? ' [' + c.found_by + ']' : ''}`);
  nFun += w.functions.length; nCant += w.cant.length; nCases += w.functions.reduce((s, f) => s + f.cases.length, 0);
  // P4: original against itself
  const r = replay(w, mp); p4cases += r.cases; p4bad += r.mismatches + r.missing;
  say(`${m}: recorded ${w.functions.length} functions, ${w.functions.reduce((s, f) => s + f.cases.length, 0)} cases; refused ${w.cant.length}; self-replay mismatches ${r.mismatches}`);
}
lines.P1 = [p1bad.length === 0, `every exported function recorded or refused with a reason; missing: ${p1bad.length} ${p1bad.join(' ')}`];
lines.P2 = [p2bad.length === 0, `must-refuse functions refused: ${refusedOK} of ${mustRefuse}; run silently: ${p2bad.length} ${p2bad.join(' ')}`];
lines.P3 = [p3bad.length === 0, `false refusals: ${p3bad.length} ${p3bad.join(' | ')}`];
lines.P4 = [p4bad === 0, `original vs itself: ${p4cases} cases, ${p4bad} mismatches`];
lines.P5 = [p5bad.length === 0, `two fresh recordings byte-identical: ${mods.length - p5bad.length} of ${mods.length} ${p5bad.join(' ')}`];
say(`TOTAL recorded functions ${nFun}, cases ${nCases}, refused ${nCant}`);

// ---- P6 correct Python ports, P9 naive controls
const ports = fs.readdirSync(path.join(TESTS, 'ports')).filter(n => /^(t|m)\d\d_.*\.py$/.test(n)).sort();
let p6c = 0, p6bad = 0, p6f = 0;
for (const p of ports) {
  const w = JSON.parse(fs.readFileSync(path.join(OUT, base(p.replace(/\.py$/, '')) + '.wish.json'), 'utf8'));
  const r = replay(w, path.join('tests', 'ports', p)); p6c += r.cases; p6bad += r.mismatches + r.missing; p6f += r.per.length;
  say(`port ${p}: functions ${r.per.length}, cases ${r.cases}, mismatches ${r.mismatches}, missing ${r.missing}`);
  for (const q of r.per) if (q.mismatches || q.missing) say(`   ${q.name}: ${q.mismatches} ${q.missing || ''} ${JSON.stringify(q.examples[0] || '').slice(0, 300)}`);
}
lines.P6 = [p6bad === 0 && p6f >= 10, `hand Python ports: ${p6f} functions in ${ports.length} files, ${p6c} cases, ${p6bad} mismatches`];
const naive = fs.readdirSync(path.join(TESTS, 'ports', 'naive')).filter(n => n.endsWith('.py')).sort();
let p9ok = true; const p9 = [];
for (const p of naive) {
  const w = JSON.parse(fs.readFileSync(path.join(OUT, base(p.replace(/\.py$/, '')) + '.wish.json'), 'utf8'));
  const r = replay(w, path.join('tests', 'ports', 'naive', p));
  if (!(r.mismatches > 0)) p9ok = false;
  p9.push(p + '=' + r.mismatches);
  say(`naive ${p}: mismatches ${r.mismatches} (${r.per.filter(q => q.mismatches).map(q => q.name + ':' + q.mismatches).join(', ')})`);
}
lines.P9 = [p9ok, `naive Python controls all fail: ${p9.join(' ')}`];

// ---- P10 exact round trip of special values (host JSON) ; the Python side is t24_echo in P6
const vals = [0, -0, NaN, Infinity, -Infinity, 5e-324, -5e-324, 1.7976931348623157e308, '\ud800', '\udfff', 'a\ud83db', '😀', '👨‍👩‍👧', '', [-0, NaN, '\ud83d'], { k: -0, s: '\ude00' }];
let p10bad = 0;
for (const v of vals) {
  const e = JSON.parse(JSON.stringify(codec.enc(v)));
  const back = codec.dec(e);
  const same = (a, b) => typeof a === 'number' ? Object.is(a, b) : typeof a === 'string' ? a === b : JSON.stringify(codec.enc(a)) === JSON.stringify(codec.enc(b));
  if (!same(v, back)) p10bad++;
}
const echo = ports.includes('t24_echo.py');
lines.P10 = [p10bad === 0 && echo, `host JSON round trip of ${vals.length} special values: ${p10bad} wrong; Python round trip via t24_echo port (in P6): ${echo ? 'included' : 'MISSING'}`];

// ---- P7 / P8 mutants
let mt = 0, mc = 0; const survivors = []; const byKind = {};
for (const m of mods.filter(n => /^(t|m)/.test(n))) {
  const res = path.join(OUT, 'mut_' + base(m) + '.json');
  const o = cp.spawnSync(process.execPath, [path.join(__dirname, 'mutate.js'), path.join('tests', m), path.join(OUT, base(m) + '.wish.json'), res], { encoding: 'utf8', cwd: __dirname, env: process.env, maxBuffer: 1 << 28 });
  if (o.status !== 0) { say('mutate failed ' + m + ' ' + o.stderr.slice(-500)); continue; }
  say(o.stdout.trim());
  for (const r of JSON.parse(fs.readFileSync(res, 'utf8'))) {
    mt++; if (r.caught) mc++; else survivors.push(r);
    const k = byKind[r.kind] || (byKind[r.kind] = [0, 0]); k[0]++; if (r.caught) k[1]++;
  }
}
fs.writeFileSync(path.join(OUT, 'survivors.txt'), survivors.map(s => `${s.module} ${s.file}:${s.line} [${s.kind}] ${s.desc}`).join('\n') + '\n');
say('mutants by kind (made, caught): ' + Object.entries(byKind).map(([k, v]) => `${k} ${v[0]}/${v[1]}`).join(', '));
lines.P7 = [mt > 0 && mc / mt >= 0.9, `mutants caught ${mc} of ${mt} (${(100 * mc / mt).toFixed(1)}%); ${survivors.length} survivors listed in out/survivors.txt (looked at by hand in REPORT)`];
const need = ['offby1', 'strmethod', 'compare', 'surrogate', 'neg0'];
lines.P8 = [need.every(k => byKind[k] && byKind[k][1] > 0), 'trap kinds caught at least once: ' + need.map(k => k + ' ' + (byKind[k] ? byKind[k][1] + '/' + byKind[k][0] : 'none')).join(', ')];

const mins = (Date.now() - T0) / 60000;
lines.P11 = [mins < 20, `final run wall time ${mins.toFixed(1)} minutes`];
say('');
for (const k of Object.keys(lines).sort((a, b) => +a.slice(1) - +b.slice(1))) say(`${k} ${lines[k][0] ? 'PASS' : 'FAIL'}: ${lines[k][1]}`);
