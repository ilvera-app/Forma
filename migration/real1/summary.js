'use strict';
// real1/summary.js: all numbers of the report come from here (reads out/*.json).
const fs = require('fs'); const path = require('path');
const D = __dirname;
const J = f => JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
const raw = J('lifted.json'); let n = 0; const rows = raw.filter(r => r.obj).map(r => ({ ...r, id: n++ }));
const built = J('out/built_0.json'); const chk = fs.existsSync(path.join(D, 'out/check.json')) ? J('out/check.json') : {};
const ctl = fs.existsSync(path.join(D, 'out/control.json')) ? J('out/control.json') : null;
const pcant = fs.existsSync(path.join(D, 'out/print_cant.json')) ? J('out/print_cant.json') : [];
const byId = new Map(rows.map(r => [r.id, r]));
const cnt = (a, f) => { const m = {}; for (const x of a) { const k = f(x); m[k] = (m[k] || 0) + 1; } return m; };
const pct = (a, b) => (100 * a / b).toFixed(1) + '%';
const sizeOf = t => 1 + ['a', 'b', 'c'].reduce((s, q) => s + (t[q] && typeof t[q] === 'object' ? sizeOf(t[q]) : 0), 0) - (t.k === 'param' || t.k === 'num' || t.k === 'bool' ? 0 : 0);
const consts = t => { const o = {}; const w = x => { const k = x.k + (x.o ? x.o : ''); o[k] = (o[k] || 0) + 1; for (const q of ['a', 'b', 'c']) if (x[q] && typeof x[q] === 'object') w(x[q]); }; w(t); return o; };
const out = []; const P = s => { out.push(s); console.log(s); };

const pcs = new Set(pcant.map(p => p.id));
const cls = b => {
  if (b.status === 'built') {
    if (pcs.has(b.id)) return "cant";
    const d = chk[b.id]; if (!d) return 'built-unchecked';
    if (d.badJs || d.badPy || d.badCore || (d.verdict || '').startsWith('PROVEN-DIFFERENT') || (d.verdict || '').startsWith('CONTRADICTION')) return 'WRONG';
    return 'built';
  }
  return "cant";
};
const reasonOf = b => {
  const r = byId.get(b.id); const sz = sizeOf(r.obj.body);
  if (pcs.has(b.id)) return 'printer: ' + pcant.find(p => p.id === b.id).why;
  if (b.why && b.why.startsWith('READ')) return b.why;
  const c = consts(r.obj.body); const names = Object.keys(c).filter(k => !['param', 'num', 'bool'].includes(k)).join(' ');
  if (sz > 8) return 'size: needs ' + sz + ' nodes (builder reaches 8); parts: ' + names;
  return 'search: ' + b.why + ' (size ' + sz + '; parts: ' + names + ')';
};
const cl = built.map(b => ({ b, c: cls(b) }));
const nBuilt = cl.filter(x => x.c === 'built').length, nWrong = cl.filter(x => x.c === 'WRONG').length, nCant = cl.filter(x => x.c === 'cant').length;
P('## Classes (180 functions)');
P('| class | count | share |'); P('|---|---|---|');
P(`| built (and right: 0 mismatches) | ${nBuilt} | ${pct(nBuilt, built.length)} |`); P(`| WRONG | ${nWrong} | ${pct(nWrong, built.length)} |`); P(`| can't | ${nCant} | ${pct(nCant, built.length)} |`);
P('');
P("## Can't reasons (ranked)");
const rc = cnt(cl.filter(x => x.c === 'cant'), x => { const r = reasonOf(x.b); return r.replace(/needs \d+ nodes/, 'needs more than 8 nodes').replace(/ \(size \d+; parts:.*\)/, '').replace(/; parts:.*/, ''); });
P('| reason | functions |'); P('|---|---|'); for (const [k, v] of Object.entries(rc).sort((a, b) => b[1] - a[1])) P(`| ${k} | ${v} |`);
P(''); P("## Every can't, with size and parts");
P('| id | repo | source (short) | reason |'); P('|---|---|---|---|');
for (const x of cl.filter(x => x.c === 'cant')) P(`| ${x.b.id} | ${byId.get(x.b.id).repo} | ${byId.get(x.b.id).src.replace(/\s+/g, ' ').slice(0, 70).replace(/\|/g, '/')} | ${reasonOf(x.b)} | ms ${x.b.ms}`);
P(''); P('## Built: structure and proof');
const bl = cl.filter(x => x.c === 'built').map(x => ({ ...x, d: chk[x.b.id] || {} }));
const sameT = bl.filter(x => x.d.sameText).length, callT = bl.filter(x => x.d.usesCall).length;
P(`built ${bl.length}: same text as the original (core form) ${sameT}; different structure ${bl.length - sameT} (of these use a call to another rebuilt function: ${callT})`);
const vc = cnt(bl, x => x.d.verdict || '-'); P('prover verdicts on built: ' + JSON.stringify(vc) + '  proven share ' + pct(vc['PROVEN-EQUAL'] || 0, bl.length));
const kinds = cnt(bl.filter(x => !x.d.sameText), x => { const o = x.d.orig, r = x.d.rebuilt; return x.d.usesCall ? 'uses a rebuilt function (call)' : 'other shape'; });
P('different structure, by kind: ' + JSON.stringify(kinds));
P(''); P('## Time');
const ms = a => a.length ? (a.reduce((s, x) => s + x.b.ms, 0) / a.length / 1000).toFixed(2) + ' s' : '-';
P(`mean READ+REBUILD per function: all ${ms(cl)}; built ${ms(cl.filter(x => x.c === 'built'))}; can't ${ms(cl.filter(x => x.c === 'cant'))}; total ${(cl.reduce((s, x) => s + x.b.ms, 0) / 1000 / 60).toFixed(1)} min`);
P(`queries to the old code: mean ${(built.reduce((s, b) => s + b.queries, 0) / built.length).toFixed(0)} per function (READ scans included)`);
P(`tier that built it: ` + JSON.stringify(cnt(built.filter(b => b.status === 'built'), b => 'tier ' + b.tier)));
P(''); P('## Check');
const ids = Object.keys(chk); const tot = k => ids.reduce((s, i) => s + (chk[i][k] || 0), 0);
P(`functions checked ${ids.length}; cases per language ${tot('n')}; mismatches: JavaScript ${tot('badJs')}, Python ${tot('badPy')}, core evaluator ${tot('badCore')}; min cases per function ${Math.min(...ids.map(i => chk[i].n))}`);
for (const x of cl.filter(x => x.c === 'WRONG')) { const d = chk[x.b.id]; P(`WRONG id ${x.b.id}: ${byId.get(x.b.id).src.slice(0, 80)} rebuilt ${d.rebuilt} first ${JSON.stringify(d.firstJs || d.firstPy || d.firstCore)} verdict ${d.verdict} ${d.witness || ''}`); }
if (ctl) { P(''); P('## Must-fail control'); P(`mutants ${ctl.made}; truly different (prover + confirmed witness) ${ctl.trulyDifferent}; caught by check inputs ${ctl.caught}; missed ${ctl.missed.length}; equivalent mutants (prover) ${ctl.proven_equal_mutants}; unknown ${ctl.unknown}`); for (const m of ctl.missed.slice(0, 5)) P('MISSED ' + JSON.stringify(m)); }
// gap list for all real functions (metadata only)
P(''); P('## Gap list over all 8,435 real functions (metadata of slice/coverage_all.json, NOT rebuilt)');
const cov = J('../slice/coverage_all.json'); const cc = cov.filter(r => r.status === "can't");
const first = cnt(cc, r => r.why[0].replace(/^lifter-refused.*/, 'lifter-refused'));
P(`all ${cov.length}; in the 180 ${cov.length - cc.length} (${pct(cov.length - cc.length, cov.length)}); outside ${cc.length}`);
P('| first blocking reason | functions | share of all |'); P('|---|---|---|');
for (const [k, v] of Object.entries(first).sort((a, b) => b[1] - a[1]).slice(0, 14)) P(`| ${k} | ${v} | ${pct(v, cov.length)} |`);
const any = {}; for (const r of cc) for (const w of new Set(r.why)) any[w] = (any[w] || 0) + 1;
P('functions touched by each blocking part (a function can have several): ' + Object.entries(any).sort((a, b) => b[1] - a[1]).slice(0, 14).map(([k, v]) => k + ' ' + v).join(', '));
fs.writeFileSync(path.join(D, 'out/SUMMARY.md'), out.join('\n') + '\n');
