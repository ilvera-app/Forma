// pr3/tools/record_extra_pr3.mjs (copy of pr1/tools/record_extra.mjs + solarDayTransit, Option<num> inputs): EXTRA RECORDER for bucket R1 (no recorded case fits the typed domain).
// Same method as cp1/record.mjs (real library, pass A pinned clock+seed, pass B shifted clock + other seed + fresh load,
// wildcard what changed), but the inputs are built FROM THE TYPED SIGNATURE (real Date objects, all-number argument lists,
// edge values). Output: pr1/rec/<lib>.extra.cases.jsonl + .lock.json (sha256 of the file + source fingerprint). cp1/rec is not touched.
// usage: node record_extra.mjs
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { makeRealLoader, callReal, AI } from '../../lw1/ts/harness.mjs';
import { clone } from '../../lw1/ts/inputs.mjs';
import { enc, key, isEngineErr } from '../../cp1/lib/codec.mjs';
import { PIN, reseed, RealDateClass as RealDate, protoCheckAndRestore } from '../../cp1/lib/pins.mjs';
const sha = (s) => createHash('sha256').update(s).digest('hex');
const OUT = AI + '/pr3/rec'; mkdirSync(OUT, { recursive: true });
const T4 = JSON.parse(readFileSync(AI + '/t4/ty1/out/results.json', 'utf8'));
const libsJ = JSON.parse(readFileSync(AI + '/rb1/libs.json', 'utf8')).libs;
const TARGETS = { suncalc: ['toDays', 'getPosition', 'civilMidnight', 'getMoonPosition', 'getMoonIllumination', 'hoursLater', 'moonHeight', 'moonHourAngle', 'getSetJ', 'solarDayTransit'], ngeohash: ['bboxes_int'] };
const FILE = { suncalc: 'index.js', ngeohash: 'main.js' };
// deterministic rng (xorshift), independent of Math.random pins
let r0 = 20261128; const rnd = () => { r0 ^= r0 << 13; r0 >>>= 0; r0 ^= r0 >>> 17; r0 ^= r0 << 5; r0 >>>= 0; return r0 / 4294967296; };
const U = (a, b) => a + (b - a) * rnd();
const EDGE_NUM = [0, -0, 1, -1, 0.5, NaN, Infinity, -Infinity, 90, -90, 180, -180, 1e10, -1e-10, 51.5, -0.1278, 2451545, 1e300, 5e-324];
const EDGE_MS = [0, 1, -1, 946728000000, 1700000000000, 1362441600000, 1e12, -1e12, 8.64e15, -8.64e15, NaN, 253402300799999, -62198755200000, 1e13];
function genDate(i) { const ms = i < EDGE_MS.length ? EDGE_MS[i] : (rnd() < 0.8 ? Math.floor(U(-2.2e12, 4.1e12)) : Math.floor(U(-8e15, 8e15))); return new Date(ms); }
function genNum(i, j, name) {
  if (i < EDGE_NUM.length && (i + j) % 3 === 0) return EDGE_NUM[(i + j) % EDGE_NUM.length];
  if (name === 'getSetJ') { // (h0, a, b, sa, sb, dt, lw, phi, decT): values in the ranges suncalc itself uses
    return [U(-0.3, 0.3), U(-1, 1), U(-1, 1), U(-1, 1), U(-1, 1), U(-20000, 20000), U(-3.2, 3.2), U(-1.6, 1.6), U(-0.45, 0.45)][j];
  }
  if (name === 'bboxes_int') { // (minLat, minLon, maxLat, maxLon, bitDepth): small boxes, small bit depth (loops grow with the box)
    if (j === 4) return [2, 4, 6, 8, 10, 12, 1, 0, 52][Math.floor(rnd() * 9)];
    return j % 2 === 0 ? U(-90, 90) : U(-180, 180);
  }
  const k = rnd(); return k < 0.4 ? U(-90, 90) : k < 0.7 ? U(-180, 180) : k < 0.85 ? Math.round(U(-500, 500)) : U(-1e6, 1e6);
}
function gen(t, i, j, name) {
  if (t === 'date') return genDate(i);
  if (t === 'Option<date>') return i % 7 === 3 ? undefined : genDate(i);
  if (t === 'num') return genNum(i, j, name);
  if (t === 'Option<num>') return i % 5 === 2 ? undefined : (rnd() < 0.5 ? Math.round(U(-720, 840)) : U(-1000, 1000));   // PR3: utcOffset in minutes, sometimes absent
  throw new Error('type ' + t);
}
function outcome(r) {
  if (r.hang) return { hang: 1 };
  if ('e' in r) { const e = r.e; const name = e && e.name ? String(e.name) : typeof e; const msg = e && e.message !== undefined ? String(e.message) : String(e); return { $throw: { name, msg, engine: isEngineErr(name, msg) } }; }
  return { ok: enc(r.v) };
}
function merge(a, b, p = 'out') {
  const nd = [];
  const m = (x, y, path) => {
    if (JSON.stringify(x) === JSON.stringify(y)) return x;
    if (Array.isArray(x) && Array.isArray(y) && x.length === y.length) return x.map((v, i) => m(v, y[i], path + '[' + i + ']'));
    if (x && y && typeof x === 'object' && typeof y === 'object' && !Array.isArray(x) && !Array.isArray(y) && Object.keys(x).join() === Object.keys(y).join()) { const o = {}; for (const k of Object.keys(x)) o[k] = m(x[k], y[k], path + '.' + k); return o; }
    nd.push(path); return { $any: 1 };
  };
  return [m(a, b, p), nd];
}
const runPass = (rows, f) => rows.map(args => { const a = clone(args); reseed(); const r = callReal(f, a); protoCheckAndRestore(); return { o: outcome(r), after: enc(a) }; });
const N = 300; const summary = {};
for (const [lib, names] of Object.entries(TARGETS)) {
  const L = libsJ.find(l => l.name === lib);
  const files = {}; for (const f of L.files) files[f] = sha(readFileSync(AI + '/rb1/repos/' + lib + '/package/' + f, 'utf8'));
  const fp = { files, all: sha(JSON.stringify(files)) };
  const file = AI + '/rb1/repos/' + lib + '/package/' + FILE[lib]; const lines = [];
  for (const name of names) {
    const t = T4.find(x => x.lib === lib && x.name === name); const T = t.params; const fkey = FILE[lib] + '::' + name;
    const seen = new Set(); const uniq = [];
    for (let i = 0; uniq.length < N && i < N * 4; i++) { const args = T.map((ty, j) => gen(ty, i, j, name)); while (args.length && args[args.length - 1] === undefined) args.pop(); const k = key(enc(args)); if (seen.has(k)) continue; seen.add(k); uniq.push({ args, k }); }
    PIN.now = 1700000000000; PIN.seed = 123456789; reseed(); const fA = makeRealLoader().get(file, name);
    const A = runPass(uniq.map(u => u.args), fA);
    PIN.now = 1700000000000 + 86400123; PIN.seed = 987654321; reseed(); const fB = makeRealLoader().get(file, name);
    const B = runPass(uniq.map(u => u.args), fB);
    PIN.now = 1700000000000; PIN.seed = 123456789; reseed();
    const st = summary[lib + '/' + name] = { cases: 0, hang: 0, nd: 0, thrown: 0, values: 0 };
    uniq.forEach((u, i) => {
      if (A[i].o.hang || B[i].o.hang) { st.hang++; return; }
      const kinds = (A[i].o.$throw ? 't' : 'v') + (B[i].o.$throw ? 't' : 'v'); let out, nd = [];
      if (kinds === 'vt' || kinds === 'tv') { out = { ok: { $any: 1 } }; nd = ['out(kind)']; }
      else if (kinds === 'tt') { const same = JSON.stringify(A[i].o) === JSON.stringify(B[i].o); out = same ? A[i].o : { $throw: { name: A[i].o.$throw.name, msg: '', engine: true } }; if (!same) nd = ['out.msg']; }
      else { const [mo, p] = merge(A[i].o.ok, B[i].o.ok, 'out'); out = { ok: mo }; nd = p; }
      const [after, nda] = merge(A[i].after, B[i].after, 'after');
      const rec = { fn: fkey, id: sha('pr1extra|' + fkey + '|' + u.k).slice(0, 12), src: 'pr1-typed-domain', in: JSON.parse(u.k), out, after };
      if (nd.length + nda.length) { rec.nd = [...nd, ...nda]; st.nd++; }
      lines.push(JSON.stringify(rec)); st.cases++; if (out.$throw) st.thrown++; else st.values++;
    });
  }
  const body = lines.join('\n') + '\n';
  const headerLine = JSON.stringify({ $header: { lib, version: L.version, source: fp, pins: { clock: 1700000000000, randomSeed: 123456789, passB: { clockShift: 86400123, seed: 987654321 } }, codec: 'cp1/lib/codec.mjs v1', created: new Date(RealDate.now()).toISOString(), note: 'pr1 extra typed-domain recording (bucket R1); method of cp1/record.mjs' } });
  writeFileSync(OUT + '/' + lib + '.extra.cases.jsonl', headerLine + '\n' + body);
  writeFileSync(OUT + '/' + lib + '.extra.lock.json', JSON.stringify({ lib, source_fingerprint: fp.all, recording_sha256: sha(headerLine + '\n' + body), n_cases: lines.length }, null, 1));
}
console.log(JSON.stringify(summary, null, 1));
