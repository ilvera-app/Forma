// split1/enc.ts: compact encoding of a WISH (types + example table) into a fixed tensor for the tiny model.
// A wish = scope (typed variables), result type, rows [inputs..., entry]; entry = value | don't care | record with holes | condition text.
// Layout per row (RF numbers, all in [-1,1]): OUT block, KIND block, PRED block, then NV variable slots (the LAST NV variables of the scope).
//   value block (VD=58): type one-hot(7) | number(14: finite,nan,+inf,-inf,-0,neg,pos,integer,log10 size,tanh(v/4),fraction,|v|<1,odd,is 0.5)
//                         | bool(1) | text(12: length, empty, len 1, first code unit, first is surrogate/letter/digit/space-punct/non-ASCII, last code unit, last==first, any lone surrogate)
//                         | list(13: length, empty, len 1, first element summary(4), last element summary(4), all equal, sorted) | record(11: a: finite,nan,tanh,int,neg,zero; b: len,empty,first,nonascii,surrogate)
//   variable slot (VD+1+REL=75): present flag | value block | relation to the OUT value (16: same type, equal, lt, gt, tanh diff, o=-x, |o-x|=1, o=2x,
//                         startsWith, endsWith, includes, x includes o, tanh length diff, len(o)=x, o=len(x), o=x*x)
//   KIND(5): eq, don't care, condition, record-field a is hole, record-field b is hole. PRED(36): condition family one-hot(10) + operand as number/text features.
// Strings are seen through UTF-16 code units (first/last unit, surrogate flags); numbers through sign / size / special-value flags (no bit patterns).
import { same, ser } from '../toyworld/core1/core.ts';
import type { V, T, Env } from '../toyworld/core1/core.ts';
import type { Entry } from '../toyworld/core1/split.ts';

export const NROWS = 16, NV = 4;
const TYPES = ['num', 'bool', 'str', 'LN', 'LS', 'LR', 'REC'];
export const tid = (t: T): number => typeof t === 'string' ? TYPES.indexOf(t) : 'list' in t ? (t.list === 'num' ? 3 : t.list === 'str' ? 4 : 5) : 6;
const th = Math.tanh;
const isSur = (c: number) => c >= 0xd800 && c <= 0xdfff;
function numB(v: number): number[] {
  const fin = Number.isFinite(v);
  return [fin ? 1 : 0, Number.isNaN(v) ? 1 : 0, v === Infinity ? 1 : 0, v === -Infinity ? 1 : 0, Object.is(v, -0) ? 1 : 0, v < 0 ? 1 : 0, v > 0 ? 1 : 0,
    fin && Math.floor(v) === v ? 1 : 0, fin ? Math.min(1, Math.log10(Math.abs(v) + 1) / 6) : 0, fin ? th(v / 4) : 0, fin ? Math.abs(v - Math.trunc(v)) : 0,
    fin && Math.abs(v) < 1 ? 1 : 0, fin && Math.floor(v) === v ? Math.abs(v) % 2 : 0, v === 0.5 ? 1 : 0];
}
function strB(s: string): number[] {
  const n = s.length, f = n ? s.charCodeAt(0) : 0, l = n ? s.charCodeAt(n - 1) : 0;
  let lone = 0; for (let i = 0; i < n; i++) { const c = s.charCodeAt(i); if (isSur(c) && !(c < 0xdc00 && i + 1 < n && isSur(s.charCodeAt(i + 1)) && s.charCodeAt(i + 1) >= 0xdc00) && !(c >= 0xdc00 && i > 0 && s.charCodeAt(i - 1) < 0xdc00 && isSur(s.charCodeAt(i - 1)))) lone = 1; }
  return [Math.min(1, n / 6), n === 0 ? 1 : 0, n === 1 ? 1 : 0, Math.min(1, f / 128), n && isSur(f) ? 1 : 0, n && /[A-Za-z]/.test(s[0]) ? 1 : 0, n && /[0-9]/.test(s[0]) ? 1 : 0,
    n && /[ \-\u0000-/]/.test(s[0]) ? 1 : 0, n && f > 127 ? 1 : 0, Math.min(1, l / 128), n && l === f ? 1 : 0, lone];
}
const strLite = (s: string) => [Math.min(1, s.length / 6), s.length ? 0 : 1, s.length ? Math.min(1, s.charCodeAt(0) / 128) : 0, s.length && s.charCodeAt(0) > 127 ? 1 : 0, s.length && isSur(s.charCodeAt(0)) ? 1 : 0];
const numLite = (v: number) => [Number.isFinite(v) ? 1 : 0, Number.isNaN(v) ? 1 : 0, Number.isFinite(v) ? th(v / 4) : 0, Number.isFinite(v) && Math.floor(v) === v ? 1 : 0, v < 0 ? 1 : 0, v === 0 ? 1 : 0];
function elemS(x: V, t: T): number[] {
  if (t === 'num') return [numLite(x as number)[0], numLite(x as number)[2], numLite(x as number)[3], 0];
  if (t === 'str') { const q = strLite(x as string); return [q[0], q[1], q[2], q[3]]; }
  const o = x as any; return [numLite(o.a)[2], numLite(o.a)[0], th(o.b.length / 4), o.b.length ? 0 : 1];
}
const Z = (n: number) => new Array(n).fill(0);
export const VD = 7 + 14 + 1 + 12 + 13 + 11;
export function valB(v: V, t: T): number[] {
  const oh = Z(7); oh[tid(t)] = 1;
  let nb = Z(14), bb = [0], sb = Z(12), lb = Z(13), rb = Z(11);
  if (t === 'num') nb = numB(v as number);
  else if (t === 'bool') bb = [v ? 1 : 0];
  else if (t === 'str') sb = strB(v as string);
  else if ('list' in t) {
    const a = v as V[], n = a.length; const e = t.list;
    let sorted = 1; if (e === 'num') for (let i = 1; i < n; i++) if (!((a[i - 1] as number) <= (a[i] as number))) sorted = 0;
    let alleq = 1; for (let i = 1; i < n; i++) if (!same(a[i], a[0])) alleq = 0;
    lb = [Math.min(1, n / 6), n === 0 ? 1 : 0, n === 1 ? 1 : 0, ...(n ? elemS(a[0], e) : Z(4)), ...(n ? elemS(a[n - 1], e) : Z(4)), n ? alleq : 0, e === 'num' && n ? sorted : 0];
  } else { const o = v as any; rb = [...numLite(o.a), ...strLite(o.b)]; }
  return [...oh, ...nb, ...bb, ...sb, ...lb, ...rb];
}
const REL = 16;
function relB(o: V, ot: T, x: V, xt: T): number[] {
  const r = Z(REL); const same_t = tid(ot) === tid(xt); r[0] = same_t ? 1 : 0;
  if (same_t) r[1] = same(o, x) ? 1 : 0;
  if (ot === 'num' && xt === 'num') { const a = o as number, b = x as number; r[2] = a < b ? 1 : 0; r[3] = a > b ? 1 : 0; r[4] = Number.isFinite(a - b) ? th((a - b) / 4) : 0; r[5] = Object.is(a, -b) ? 1 : 0; r[6] = Math.abs(a - b) === 1 ? 1 : 0; r[7] = a === 2 * b ? 1 : 0; r[15] = a === b * b ? 1 : 0; }
  if (ot === 'str' && xt === 'str') { const a = o as string, b = x as string; r[8] = a.startsWith(b) ? 1 : 0; r[9] = a.endsWith(b) ? 1 : 0; r[10] = a.includes(b) ? 1 : 0; r[11] = b.includes(a) ? 1 : 0; r[12] = th((a.length - b.length) / 4); }
  if (typeof ot === 'object' && 'list' in ot && same_t) {
    const a = o as V[], b = x as V[]; r[8] = a.length >= b.length && same(a.slice(0, b.length), b) ? 1 : 0; r[9] = a.length >= b.length && same(a.slice(a.length - b.length), b) ? 1 : 0; r[12] = th((a.length - b.length) / 4);
  }
  if (xt === 'num' && (ot === 'str' || (typeof ot === 'object' && 'list' in ot))) r[13] = (o as any).length === x ? 1 : 0;
  if (ot === 'num' && (xt === 'str' || (typeof xt === 'object' && 'list' in xt))) r[14] = (x as any).length === o ? 1 : 0;
  return r;
}
// ---- condition texts (from core1 split rules) ----
const FAMS: [RegExp, number][] = [[/^floor\(w\) = /, 0], [/^lt\(w, /, 1], [/^le\(w, /, 2], [/^lt\(.*, w\)/, 3], [/^le\(.*, w\)/, 4], [/^w !== /, 5], [/^length = /, 6], [/^char at /, 7], [/^trunc\(w\) in /, 8], [/^out of range/, 8], [/^w in /, 9], [/^w\[/, 9]];
function parseOperand(s: string): V | null {
  s = s.trim();
  if (s === 'NaN') return NaN; if (s === 'Infinity') return Infinity; if (s === '-Infinity') return -Infinity; if (s === '-0') return -0; if (s === 'T') return true; if (s === 'F') return false;
  try { const j = JSON.parse(s); if (typeof j === 'number' || typeof j === 'string') return j; } catch { }
  return null;
}
function predB(d: string): number[] {
  const f = Z(10); let fam = FAMS.find(([re]) => re.test(d)); if (fam) f[fam[1]] = 1;
  const m = d.match(/(?:w, |^floor\(w\) = |^length = |= )(.+?)(?:\)? = (?:true|false)|\)?$)/);
  let op: V | null = null; const mm = d.match(/^(?:lt|le)\(w, (.*)\) = (true|false)$/) || d.match(/^(?:lt|le)\((.*), w\) = (true|false)$/);
  let truth = 0;
  if (mm) { op = parseOperand(mm[1]); truth = mm[2] === 'true' ? 1 : 0; }
  else if (/^w !== /.test(d)) op = parseOperand(d.slice(7));
  else if (/^floor\(w\) = /.test(d)) op = parseOperand(d.slice(12));
  else if (/^length = /.test(d)) op = parseOperand(d.slice(9));
  else if (/^char at /.test(d)) { const q = d.match(/^char at (.*) = (.*)$/); if (q) op = parseOperand(q[2]); }
  void m;
  const nb = typeof op === 'number' ? numB(op) : Z(14), sbk = typeof op === 'string' ? strB(op) : Z(12);
  return [...f, truth, ...nb, ...sbk.slice(0, 11)];
}
export const PD = 36;
export const SLOT = VD + 1 + REL;
export const RF = VD + 5 + PD + NV * SLOT;
// default value of a type (for don't care / holes)
export function dflt(t: T): V { return t === 'num' ? 0 : t === 'bool' ? false : t === 'str' ? '' : typeof t === 'object' && 'list' in t ? [] : { a: 0, b: '' }; }
function fillHoles(en: Entry, t: T, holes: boolean[]): V {
  if (en.k === 'eq') return en.v;
  if (en.k === 'rec') { const o: any = {}; (t as any).rec.forEach(([f, u]: [string, T], i: number) => { const x = en.f[f]; if (x.k === 'eq') o[f] = x.v; else { o[f] = dflt(u); holes[i] = true; } }); return o; }
  return dflt(t);
}
export type Ctx = [string, T][];
export type Wish = { ctx: Ctx; rt: T; envs: Env[]; entries: Entry[] };
export function pickRows(n: number, K = NROWS): number[] {   // which rows the model sees: first K-4, then the last 4 (new counter-examples are appended at the end)
  if (n <= K) return Array.from({ length: n }, (_, i) => i);
  const a = Array.from({ length: K - 4 }, (_, i) => i); for (let i = n - 4; i < n; i++) a.push(i); return a;
}
// encode a wish into Float32Array(NROWS * RF) (+ mask)
export function encodeWish(w: Wish, out?: Float32Array): Float32Array {
  const X = out ?? new Float32Array(NROWS * RF); X.fill(0);
  const rows = pickRows(w.envs.length);
  const vs = w.ctx.slice(-NV);
  rows.forEach((q, ri) => {
    const base = ri * RF; const en = w.entries[q]; const holes = [false, false];
    const ov = fillHoles(en, w.rt, holes);
    X.set(valB(ov, w.rt), base);
    X[base + VD + (en.k === 'eq' ? 0 : en.k === 'any' ? 1 : en.k === 'pred' ? 2 : 0)] = 1;
    if (holes[0]) X[base + VD + 3] = 1; if (holes[1]) X[base + VD + 4] = 1;
    if (en.k === 'pred') X.set(predB(en.d), base + VD + 5);
    vs.forEach(([n, t], j) => {
      const v = w.envs[q][n]; const b = base + VD + 5 + PD + j * SLOT;
      X[b] = 1; X.set(valB(v, t), b + 1); X.set(en.k === 'eq' || en.k === 'rec' ? relB(ov, w.rt, v, t) : Z(REL), b + 1 + VD);
    });
  });
  return X;
}
export const rowMask = (n: number): number[] => { const m = Z(NROWS); for (let i = 0; i < Math.min(n, NROWS); i++) m[i] = 1; return m; };
export { ser };
