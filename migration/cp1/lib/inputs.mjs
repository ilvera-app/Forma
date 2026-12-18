// cp1/lib/inputs.mjs: input sources for the recorder. Sources (each case carries its source tag):
//  gen      lw1 generator (hints from how the source uses each parameter) + hand-aimed generators (lw1/ts/aim.mjs)
//  src1     inputs of the earlier src1 cases (ck1-style aimed + literals + regex-made + mutation + rich values)
//  aimed    ck1 module material (lib/modlits.py: literals of the WHOLE module, regex classes, unicode kinds) spliced into gen rows
//  trap     rust-anything style TRAP corpus (their STRING_TRAPS, regex traps, numeric traps, one parameter at a time), see TRAPS.md
//  derived  one string argument derived from another (substring / upper-cased piece), half of the time like rust-anything
//  harvest  calls with literal arguments found in the library's own tests and README (harvest.mjs)
//  libcall  the library's own recorded calls (ty1/out/obs.json)
import { readFileSync, existsSync } from 'node:fs';
import { mkRng, paramHints, literalPool, genArgs, clone } from '../../lw1/ts/inputs.mjs';
import { AIM } from '../../lw1/ts/aim.mjs';
import { dec } from './codec.mjs';
const AI = (process.env.FORMA_MIGRATION_ROOT + '');
// ---- TRAP CORPUS (values copied in spirit from rust-anything src/app.rs STRING_TRAPS, src/harness.rs trap_values, src/risks.rs REGEX_TRAPS; MIT/Apache-2.0, see ext/rust-anything/LICENSE-MIT)
export const STRING_TRAPS = ['héllo wörld', '👍🏽 thumbs', '日本語', '', 'e\u0301', 'İstanbul', 'straße', 'ılık ırmak', '👨\u200D👩\u200D👧 family', 'a\u00A0b',
  'ΣΊΣΥΦΟΣ', 'a😀b', '\uFEFFbom', 'a²b x½ y①', 'aⅠb Ⅻ', 'a𐐀b 𝐀bc', 'कि ٣٤',
  // cp1 additions: JS-specific traps (lone surrogates, line terminators, 0x85, NUL, __proto__ keys)
  'a\uD83Db', '\uDE00x', '\u2028\u2029', 'a\u0085b', 'a\0b', '__proto__', 'constructor', ' \t\r\n ', 'x'.repeat(300)];
export const REGEX_TRAPS = ['Iı İi', 'K \u212A k', 'ſ s S', 'x\u200Dy 👨\u200D👩\u200D👧', 'a\u00A0b\u2009c\u3000d', '١٢٣ ٤٥', '𝟘𝟙 ²³', "snake_case foo-bar o'neil", 'ǅungla Ǆ', 'one\r\ntwo\u2028three\u0085four', 'cafe\u0301 café', 'ΣΑΣ σας ς'];
export const NUM_TRAPS = [-7, -1, 0, -0, 1, 2147483648, -2147483649, 9007199254740993, 2 ** 53, -(2 ** 53), 1e21, 1e-7, 5e-324, 1.7976931348623157e308, -7.5, 0.1, 0.30000000000000004, NaN, Infinity, -Infinity, 255, 256, 65536, 0.5, -0.5, 1.5, 2.5];
export const ANY_TRAPS = [null, undefined, true, false, [], [''], [0], ['b', 'a', 'B', 'é', '10', '9', 'a'], [1, 2], {}, { a: 1 }, { zebra: 1, apple: 2, 10: 3, 2: 4, é: 5, Apple: 6 }, { n: 9007199254740993, f: 1e21, t: 0.1 }, 10n, new Map([[1, 2]]), new Set([1]), new Date(0), /a/g, () => 1, Symbol('s'), new Uint8Array([1, 2]), Object.create(null), [, 1], new String('abc'), new Number(3)];
const usesRegex = (text) => /RegExp\(|(^|[=(,:!&|?{}\s])\/[^\/\n*][^\n]*\/[gimsuyd]*\s*[.;,)\]]/.test(text);
export function srcOneTrap(srcText, hs) { return { regex: usesRegex(srcText), n: hs.length }; }
// wire format of src1 -> value
export function wireDec(w) {
  if (w === null || typeof w !== 'object') return w;
  if ('u' in w) return undefined; if ('n' in w) return w.n === 'NaN' ? NaN : w.n === 'Infinity' ? Infinity : w.n === '-Infinity' ? -Infinity : -0;
  if ('big' in w) return BigInt(w.big); if ('f' in w) return () => undefined; if ('r' in w) return new RegExp(w.r[0], w.r[1]); if ('d' in w) return new Date(w.d === 'NaN' ? NaN : w.d);
  if ('e' in w) { const e = new Error(w.e[1]); e.name = w.e[0]; return e; }
  if ('a' in w) { const a = w.a.map(wireDec); for (const [k, v] of w.x || []) a[k] = wireDec(v); return a; }
  if ('o' in w) { const o = {}; for (const [k, v] of w.o) o[k] = wireDec(v); return o; }
  return w;
}
let POOL = null, SRC1 = {}, HARV = null, OBS = null;
const lazy = () => {
  if (!POOL) POOL = existsSync(AI + '/cp1/out/pool.json') ? JSON.parse(readFileSync(AI + '/cp1/out/pool.json', 'utf8')) : {};
  if (!HARV) HARV = existsSync(AI + '/cp1/out/harvest.json') ? JSON.parse(readFileSync(AI + '/cp1/out/harvest.json', 'utf8')) : {};
  if (!OBS) OBS = existsSync(AI + '/ty1/out/obs.json') ? JSON.parse(readFileSync(AI + '/ty1/out/obs.json', 'utf8')) : {};
};
const poolNum = (x) => (x && typeof x === 'object' && '$n' in x) ? dec(x) : x;
function src1Cases(lib) { if (!(lib in SRC1)) { const f = AI + '/src1/out/cases_' + lib + '.json'; SRC1[lib] = existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : {}; } return SRC1[lib]; }
// returns [{src, args}] (args = fresh JS values)
export function buildInputs({ lib, file, name, fnNode, sf, text, seed = 20261127, caps = {} }) {
  lazy();
  const key = lib + '/' + name; const out = [];
  const hs = paramHints(fnNode, sf); const pool = literalPool(text); const R = mkRng(seed);
  const add = (src, args) => out.push({ src, args });
  // gen
  for (let i = 0; i < (caps.gen ?? 250); i++) add('gen', clone(AIM[key] && R.r() < 0.7 ? AIM[key](R) : genArgs(hs, R, pool)));
  // src1
  const sc = src1Cases(lib)[file + '::' + name]; let n1 = 0;
  if (sc) for (const c of sc.cases) { if (n1++ >= (caps.src1 ?? 220)) break; try { add('src1', c.in.map(wireDec)); } catch { } }
  const bases = out.filter(o => o.src === 'gen').slice(0, 40).map(o => o.args);
  const base = (k) => clone(bases[k % Math.max(1, bases.length)] ?? hs.map(() => undefined));
  // aimed (ck1 module material)
  const P = POOL[lib + '/' + file] || { strs: [], nums: [] };
  const np = hs.length || 1;
  for (let i = 0; i < (caps.aimed ?? 160) && (P.strs.length || P.nums.length); i++) {
    const a = base(R.int(40)); if (!a.length) break; const k = R.int(a.length); const h = hs[k]?.hints ?? new Set();
    const wantNum = h.has('num') && !h.has('str') ? true : (!h.has('str') && R.r() < 0.4);
    a[k] = wantNum && P.nums.length ? poolNum(R.pick(P.nums)) : (P.strs.length ? R.pick(P.strs) : a[k]);
    if (R.r() < 0.3 && a.length > 1) { const j = R.int(a.length); if (P.strs.length) a[j] = R.pick(P.strs); }
    add('aimed', a);
  }
  // trap: every trap value in every parameter, one at a time, other arguments from base rows
  const rx = usesRegex(text); let nt = 0;
  const strTraps = [...STRING_TRAPS, ...(rx ? REGEX_TRAPS : [])];
  for (let k = 0; k < np && nt < (caps.trap ?? 700); k++) {
    const h = hs[k]?.hints ?? new Set(); const sets = [ANY_TRAPS.slice(0, 5)];
    if (!h.size || h.has('str') || h.has('arr')) sets.push(strTraps); if (!h.size || h.has('num')) sets.push(NUM_TRAPS); if (!h.size || h.has('arr') || h.has('obj')) sets.push(ANY_TRAPS.slice(5));
    for (const bi of [0, 7]) for (const v of sets.flat()) { const a = base(bi); while (a.length < np) a.push(undefined); a[k] = (typeof v === 'object' && v !== null) ? clone(v) : v; add('trap', a); nt++; }
  }
  // derived: a string argument derived from another
  for (let i = 0; i < (caps.derived ?? 60); i++) {
    const a = base(R.int(40)); const si = a.map((x, j) => typeof x === 'string' ? j : -1).filter(j => j >= 0);
    if (si.length < 2) { if (si.length === 1 && np >= 2 && i < 20) { const t = R.int(np); if (t !== si[0] && np > 1) { const s = a[si[0]]; if (s.length) { const st = R.int(s.length); a[t] = s.slice(st, st + 1 + R.int(s.length - st)); add('derived', a); } } } continue; }
    const from = R.pick(si), to = R.pick(si); if (from === to || !a[from].length) continue;
    const s = [...a[from]]; const st = R.int(s.length); let piece = s.slice(st, st + 1 + R.int(s.length - st)).join(''); if (R.int(4) === 0) piece = piece.toUpperCase(); a[to] = piece; add('derived', a);
  }
  // harvest
  for (const h of HARV[key] || []) add('harvest', dec(h.args));
  // libcall
  const lc = OBS[lib + '/' + name]?.lib?.samples || [];
  for (const s of lc) { try { add('libcall', JSON.parse(s)); } catch { } }
  return out;
}
