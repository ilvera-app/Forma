// equiv1/lib.ts: a SOUND equivalence prover for pure core1 programs (same params, same types).
// Method: (1) parse + type + inline lets + name binders by depth ('@0','@1',..)
//         (2) normalise with the rewrite rules in RULES (each true under exact JS semantics; each tested in test_rules.ts)
//         (3) lift every `if` to the top (all core1 operations are pure and total), turn and/or/not/le/bool-eq into ifs,
//             then rebuild the decision tree by Shannon expansion over its atoms in a fixed order (a reduced ordered decision
//             diagram whose leaves are normal terms). Booleans are finite, so this part is an exhaustive proof.
//             Atoms are related only by facts true in JS (lt/eq/NaN trichotomy, var===literal substitution).
//         (4) equal normal forms => PROVEN-EQUAL. Otherwise a witness search (checked by both core1 evaluators) => PROVEN-DIFFERENT, else UNKNOWN.
import { evalA, compileB, same, ser, toJ, fromJ, size } from '../core1/core.ts';
import type { E, V, Prog } from '../core1/core.ts';

// ---------------------------------------------------------------- parse the printed form (core1 `show`) back to E
export function parseShow(src: string): E {
  let p = 0;
  const ws = () => { while (p < src.length && src[p] === ' ') p++; };
  const eat = (s: string) => { ws(); if (src.substr(p, s.length) !== s) throw new Error(`parse: expected ${s} at ${p}: ${src.slice(p, p + 20)}`); p += s.length; };
  const peek = (s: string) => { ws(); return src.substr(p, s.length) === s; };
  const ident = () => { ws(); const m = /^[A-Za-z_][A-Za-z0-9_]*/.exec(src.slice(p)); if (!m) throw new Error('parse: ident at ' + p + ': ' + src.slice(p, p + 20)); p += m[0].length; return m[0]; };
  function prim(): E {
    ws();
    const c = src[p];
    if (c === '"') { let q = p + 1; while (src[q] !== '"') { if (src[q] === '\\') q++; q++; if (q > src.length) throw new Error('parse: string'); } const s = JSON.parse(src.slice(p, q + 1)); p = q + 1; return ['lit', s]; }
    if (c === '-' || (c >= '0' && c <= '9')) { const m = /^-?\d+(\.\d+)?([eE][+-]?\d+)?/.exec(src.slice(p)); if (!m) throw new Error('parse: number'); p += m[0].length; return ['lit', Number(m[0])]; }
    if (c === '{') {
      if (src.substr(p, 8) === '{"$num":') { const q = src.indexOf('}', p); const o = JSON.parse(src.slice(p, q + 1)); p = q + 1; return ['lit', o]; }
      p++; const fs: [string, E][] = []; ws();
      while (!peek('}')) { const f = ident(); eat(':'); fs.push([f, expr()]); if (peek(',')) eat(','); }
      eat('}'); return ['rec', fs];
    }
    if (c === '[') { p++; const xs: E[] = []; while (!peek(']')) { xs.push(expr()); if (peek(',')) eat(','); } eat(']'); return ['list', '?', ...xs]; }
    if (c === '(') { eat('('); eat('let'); const v = ident(); eat('='); const a = expr(); eat('in'); const b = expr(); eat(')'); return ['let', v, a, b]; }
    const id = ident();
    if (id === 'true') return ['lit', true];
    if (id === 'false') return ['lit', false];
    if (!peek('(')) return ['var', id];
    eat('(');
    if (id === 'map' || id === 'filter') { const l = expr(); eat(','); const x = ident(); eat('=>'); const b = expr(); eat(')'); return [id, l, x, b]; }
    if (id === 'fold') { const l = expr(); eat(','); const i = expr(); eat(','); eat('('); const a = ident(); eat(','); const x = ident(); eat(')'); eat('=>'); const b = expr(); eat(')'); return ['fold', l, i, a, x, b]; }
    const args: E[] = []; while (!peek(')')) { args.push(expr()); if (peek(',')) eat(','); } eat(')');
    return [id, ...args];
  }
  function expr(): E { let e = prim(); while (src[p] === '.' && /[A-Za-z_]/.test(src[p + 1] ?? '')) { p++; e = ['get', e, ident()]; } return e; }
  const r = expr(); ws(); if (p !== src.length) throw new Error('parse: trailing at ' + p); return r;
}

// ---------------------------------------------------------------- basics
const TRUE: E = ['lit', true], FALSE: E = ['lit', false];
export const L = (v: V): E => ['lit', toJ(v)];
const isLit = (e: E) => e[0] === 'lit';
const lv = (e: E): V => fromJ(e[1]);
const isNum = (e: E, v?: number) => e[0] === 'lit' && typeof lv(e) === 'number' && (v === undefined || Object.is(lv(e), v));
const isStr = (e: E) => e[0] === 'lit' && typeof lv(e) === 'string';
const GIVEUP = 'GIVEUP';
let ticks = 0, TICKMAX = 400000;
const tick = () => { if (++ticks > TICKMAX) throw new Error(GIVEUP); };

const KM = new WeakMap<object, string>();
export function K(e: E): string {
  let k = KM.get(e); if (k !== undefined) return k;
  switch (e[0]) {
    case 'lit': k = 'L' + ser(lv(e)); break;
    case 'var': k = 'v' + e[1]; break;
    case 'list': k = 'list(' + e.slice(2).map(K).join(',') + ')'; break;
    case 'rec': k = 'rec(' + (e[1] as [string, E][]).map(([f, x]) => f + ':' + K(x)).join(',') + ')'; break;
    case 'get': k = 'get(' + K(e[1]) + '.' + e[2] + ')'; break;
    case 'map': case 'filter': k = e[0] + '(' + K(e[1]) + ',' + e[2] + ',' + K(e[3]) + ')'; break;
    case 'fold': k = 'fold(' + K(e[1]) + ',' + K(e[2]) + ',' + e[3] + ',' + e[4] + ',' + K(e[5]) + ')'; break;
    default: k = e[0] + '(' + e.slice(1).map(x => Array.isArray(x) ? K(x) : String(typeof x === 'object' ? JSON.stringify(x) : x)).join(',') + ')';
  }
  KM.set(e, k); return k;
}
export function mentions(e: E, names: Set<string>): boolean {
  switch (e[0]) {
    case 'lit': return false;
    case 'var': return names.has(e[1]);
    case 'list': return e.slice(2).some((x: E) => mentions(x, names));
    case 'rec': return (e[1] as [string, E][]).some(([, x]) => mentions(x, names));
    case 'map': case 'filter': return mentions(e[1], names) || mentions(e[3], names);
    case 'fold': return mentions(e[1], names) || mentions(e[2], names) || mentions(e[5], names);
    default: return e.slice(1).some((x: any) => Array.isArray(x) && mentions(x, names));
  }
}
function subst(e: E, m: Map<string, E>): E {
  switch (e[0]) {
    case 'lit': return e;
    case 'var': return m.get(e[1]) ?? e;
    case 'list': return ['list', e[1], ...e.slice(2).map((x: E) => subst(x, m))];
    case 'rec': return ['rec', (e[1] as [string, E][]).map(([f, x]) => [f, subst(x, m)])];
    case 'map': case 'filter': return [e[0], subst(e[1], m), e[2], subst(e[3], m)];
    case 'fold': return ['fold', subst(e[1], m), subst(e[2], m), e[3], e[4], subst(e[5], m), e[6]];
    default: return e.map((x: any, i: number) => i > 0 && Array.isArray(x) ? subst(x, m) : x);
  }
}

// ---------------------------------------------------------------- typing + preparation
type Tp = any;
const tcompat = (a: Tp, b: Tp): boolean => a === '?' || b === '?' || (typeof a === 'string' || typeof b === 'string' ? a === b
  : 'list' in a && 'list' in b ? tcompat(a.list, b.list) : 'rec' in a && 'rec' in b && a.rec.length === b.rec.length && a.rec.every((p: any, i: number) => p[0] === b.rec[i][0] && tcompat(p[1], b.rec[i][1])));
const tjoin = (a: Tp, b: Tp): Tp => a === '?' ? b : b === '?' ? a : (typeof a === 'object' && 'list' in a && typeof b === 'object' && 'list' in b) ? { list: tjoin(a.list, b.list) } : (typeof a === 'object' && 'rec' in a && typeof b === 'object' && 'rec' in b) ? { rec: a.rec.map((p: any, i: number) => [p[0], tjoin(p[1], b.rec[i][1])]) } : a;
const need = (a: Tp, b: Tp, what: string) => { if (!tcompat(a, b)) throw new Error('type error in ' + what); };
type Sc = Map<string, { e: E; t: Tp }>;
export function prep(e: E, sc: Sc, d: number): [E, Tp] {
  const P = (x: E, s = sc, dd = d) => prep(x, s, dd);
  switch (e[0]) {
    case 'lit': { const v = fromJ(e[1]); return [L(v), typeof v === 'number' ? 'num' : typeof v === 'boolean' ? 'bool' : 'str']; }
    case 'var': { const b = sc.get(e[1]); if (!b) throw new Error('unbound ' + e[1]); return [b.e, b.t]; }
    case 'let': { const [x, tx] = P(e[2]); return P(e[3], new Map(sc).set(e[1], { e: x, t: tx })); }
    case 'add': case 'sub': case 'mul': case 'div': case 'mod': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]); need(ta, 'num', e[0]); need(tb, 'num', e[0]); return [[e[0], a, b], 'num']; }
    case 'neg': case 'floor': { const [a, ta] = P(e[1]); need(ta, 'num', e[0]); return [[e[0], a], 'num']; }
    case 'lt': case 'le': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]); need(ta, tb, e[0]); if (ta !== 'num' && ta !== 'str') throw new Error('lt type'); return [[e[0], a, b, ta], 'bool']; }
    case 'eq': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]); need(ta, tb, 'eq'); if (typeof ta !== 'string') throw new Error('eq type'); return [['eq', a, b, ta], 'bool']; }
    case 'not': { const [a, ta] = P(e[1]); need(ta, 'bool', 'not'); return [['not', a], 'bool']; }
    case 'and': case 'or': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]); need(ta, 'bool', e[0]); need(tb, 'bool', e[0]); return [[e[0], a, b], 'bool']; }
    case 'if': { const [c, tc] = P(e[1]), [a, ta] = P(e[2]), [b, tb] = P(e[3]); need(tc, 'bool', 'if'); need(ta, tb, 'if'); return [['if', c, a, b], tjoin(ta, tb)]; }
    case 'cat': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]); need(ta, 'str', 'cat'); need(tb, 'str', 'cat'); return [['cat', a, b], 'str']; }
    case 'slen': { const [a, ta] = P(e[1]); need(ta, 'str', 'slen'); return [['slen', a], 'num']; }
    case 'slice': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]), [c, tc] = P(e[3]); need(ta, 'str', 'slice'); need(tb, 'num', 'slice'); need(tc, 'num', 'slice'); return [['slice', a, b, c], 'str']; }
    case 'sindex': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]); need(ta, 'str', 'sindex'); need(tb, 'str', 'sindex'); return [['sindex', a, b], 'num']; }
    case 'sat': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]); need(ta, 'str', 'sat'); need(tb, 'num', 'sat'); return [['sat', a, b], 'str']; }
    case 'list': { let et: Tp = e[1] ?? '?'; const xs = e.slice(2).map((x: E) => { const [a, ta] = P(x); need(ta, et, 'list'); et = tjoin(et, ta); return a; }); return [['list', et, ...xs], { list: et }]; }
    case 'llen': { const [a, ta] = P(e[1]); if (ta === '?' ? false : typeof ta === 'string' || !('list' in ta)) throw new Error('llen'); return [['llen', a], 'num']; }
    case 'lget': { const [a, ta] = P(e[1]), [i, ti] = P(e[2]), [dd, td] = P(e[3]); need(ti, 'num', 'lget'); if (typeof ta === 'string' && ta !== '?') throw new Error('lget'); const et = ta === '?' ? '?' : ta.list; need(et, td, 'lget'); return [['lget', a, i, dd], tjoin(et, td)]; }
    case 'lcat': { const [a, ta] = P(e[1]), [b, tb] = P(e[2]); need(ta, tb, 'lcat'); return [['lcat', a, b], tjoin(ta, tb)]; }
    case 'map': case 'filter': {
      const [l, tl] = P(e[1]); if (typeof tl === 'string') throw new Error('map list'); const et = tl.list; const nm = '@' + d;
      const [b, tb] = P(e[3], new Map(sc).set(e[2], { e: ['var', nm, et], t: et }), d + 1);
      if (e[0] === 'filter') { need(tb, 'bool', 'filter'); return [['filter', l, nm, b], tl]; }
      return [['map', l, nm, b], { list: tb }];
    }
    case 'fold': {
      const [l, tl] = P(e[1]); if (typeof tl === 'string') throw new Error('fold list'); const [i, ti] = P(e[2]); const et = tl.list; const a = '@' + d, x = '@' + (d + 1);
      const [b, tb] = P(e[5], new Map(sc).set(e[3], { e: ['var', a, ti], t: ti }).set(e[4], { e: ['var', x, et], t: et }), d + 2);
      need(tb, ti, 'fold'); return [['fold', l, i, a, x, b, ti], tjoin(ti, tb)];
    }
    case 'rec': { const fs = (e[1] as [string, E][]).map(([f, x]) => { const [a, ta] = P(x); return [f, a, ta] as [string, E, Tp]; }); return [['rec', fs.map(([f, a]) => [f, a])], { rec: fs.map(([f, , t]) => [f, t]) }]; }
    case 'get': { const [r, tr] = P(e[1]); if (typeof tr === 'string' || !('rec' in tr)) throw new Error('get'); const f = tr.rec.find((q: any) => q[0] === e[2]); if (!f) throw new Error('field'); return [['get', r, e[2], f[1]], f[1]]; }
  }
  throw new Error('unknown idea ' + e[0]);
}
export function prepProg(pr: Prog): E {
  const sc: Sc = new Map(); for (const [n, t] of pr.params) sc.set(n, { e: ['var', n, t], t });
  const [b, tb] = prep(pr.body, sc, 0); need(tb, pr.ret, 'return'); return b;
}

// ---------------------------------------------------------------- rewrite rules
export type Rule = { id: string; ops: string[]; reason: string; fn: (e: E) => E | null; samples?: (rx: RX) => E[] };
export type RX = { n: () => E; s: () => E; b: () => E; l: () => E; c: (...a: V[]) => E; v: (name: string, t: Tp) => E; nl: () => E };
const isNumCtx = (e: E) => e[0] === 'slen' || e[0] === 'llen' || e[0] === 'sindex' || (e[0] === 'floor') || (e[0] === 'lit' && typeof lv(e) === 'number' && Number.isInteger(lv(e) as number));
const tagT = (e: E) => e[3];
const nnInt = (e: E) => e[0] === 'slen' || e[0] === 'llen';
const toIntJS = (x: number) => Number.isNaN(x) ? 0 : !Number.isFinite(x) ? x : Math.trunc(x) + 0;
export const RULES: Rule[] = [
  { id: 'fold_const', ops: ['add', 'sub', 'mul', 'div', 'mod', 'neg', 'floor', 'lt', 'le', 'eq', 'not', 'and', 'or', 'cat', 'slen', 'slice', 'sindex', 'sat'],
    reason: 'a node whose children are all literals is computed by the core1 evaluator itself',
    fn: e => (e.slice(1).every((x: any) => !Array.isArray(x) || isLit(x)) && e.length > 1 ? L(evalA(e, {}) as V) : null),
    samples: rx => [['add', rx.c(0), rx.c(-0)], ['mul', rx.c(NaN), rx.c(2)], ['lt', rx.c('a'), rx.c('b'), 'str'], ['eq', rx.c(NaN), rx.c(NaN), 'num'], ['slice', rx.c('héllo'), rx.c(-2), rx.c(Infinity)], ['sat', rx.c('ab'), rx.c(-0)], ['and', rx.c(true), rx.c(false)], ['mod', rx.c(-5), rx.c(3)], ['neg', rx.c(0)], ['floor', rx.c(-0.5)], ['sindex', rx.c('abc'), rx.c('c')], ['slen', rx.c('😀')], ['div', rx.c(1), rx.c(-0)], ['cat', rx.c('a'), rx.c('')], ['le', rx.c('b'), rx.c('b'), 'str'], ['not', rx.c(true)], ['or', rx.c(false), rx.c(true)], ['sub', rx.c(Infinity), rx.c(Infinity)]] },
  // ----- booleans become ifs
  { id: 'not_def', ops: ['not'], reason: 'not(a) = if(a,false,true)', fn: e => mk(['if', e[1], FALSE, TRUE]), samples: rx => [['not', rx.b()]] },
  { id: 'and_def', ops: ['and'], reason: 'and(a,b) = a ? b : false (both sides pure and total)', fn: e => mk(['if', e[1], e[2], FALSE]), samples: rx => [['and', rx.b(), rx.b()]] },
  { id: 'or_def', ops: ['or'], reason: 'or(a,b) = a ? true : b', fn: e => mk(['if', e[1], TRUE, e[2]]), samples: rx => [['or', rx.b(), rx.b()]] },
  { id: 'le_def', ops: ['le'], reason: 'a<=b iff a<b or a===b, for numbers (NaN: all three false) and strings', fn: e => mk(['if', mk(['lt', e[1], e[2], e[3]]), TRUE, mk(['eq', e[1], e[2], e[3]])]), samples: rx => [['le', rx.n(), rx.n(), 'num'], ['le', rx.s(), rx.s(), 'str']] },
  { id: 'eq_bool_def', ops: ['eq'], reason: 'a===b on booleans is if(a,b,not b)', fn: e => tagT(e) === 'bool' ? mk(['if', e[1], e[2], mk(['if', e[2], FALSE, TRUE])]) : null, samples: rx => [['eq', rx.b(), rx.b(), 'bool']] },
  // ----- if
  { id: 'if_const', ops: ['if'], reason: 'if(true,a,b)=a, if(false,a,b)=b', fn: e => isLit(e[1]) ? (lv(e[1]) ? e[2] : e[3]) : null, samples: rx => [['if', rx.c(true), rx.n(), rx.n()], ['if', rx.c(false), rx.s(), rx.s()]] },
  { id: 'if_same', ops: ['if'], reason: 'if(c,a,a)=a (c is pure and total)', fn: e => K(e[2]) === K(e[3]) ? e[2] : null, samples: rx => { const a = rx.n(); return [['if', rx.b(), a, a]]; } },
  { id: 'if_if', ops: ['if'], reason: 'if(if(a,b,c),x,y) = if(a, if(b,x,y), if(c,x,y))', fn: e => e[1][0] === 'if' ? mk(['if', e[1][1], mk(['if', e[1][2], e[2], e[3]]), mk(['if', e[1][3], e[2], e[3]])]) : null, samples: rx => [['if', ['if', rx.b(), rx.b(), rx.b()], rx.n(), rx.n()]] },
  // ----- numbers
  { id: 'comm', ops: ['add', 'mul'], reason: 'IEEE + and * are commutative (NaN, zeros, infinities included); operands sorted by key', fn: e => K(e[1]) > K(e[2]) ? mk([e[0], e[2], e[1]]) : null, samples: rx => [['add', rx.n(), rx.n()], ['mul', rx.n(), rx.n()]] },
  { id: 'mul_one', ops: ['mul'], reason: 'x*1 = x for every double (also NaN, -0)', fn: e => isNum(e[2], 1) ? e[1] : isNum(e[1], 1) ? e[2] : null, samples: rx => [['mul', rx.n(), rx.c(1)], ['mul', rx.c(1), rx.n()]] },
  { id: 'mul_negone', ops: ['mul'], reason: 'x*(-1) = -x exactly (sign flip, also zeros, NaN)', fn: e => isNum(e[2], -1) ? mk(['neg', e[1]]) : isNum(e[1], -1) ? mk(['neg', e[2]]) : null, samples: rx => [['mul', rx.n(), rx.c(-1)], ['mul', rx.c(-1), rx.n()]] },
  { id: 'neg_neg', ops: ['neg'], reason: '-(-x) = x (sign bit flipped twice)', fn: e => e[1][0] === 'neg' ? e[1][1] : null, samples: rx => [['neg', ['neg', rx.n()]]] },
  { id: 'add_negzero', ops: ['add'], reason: 'x + (-0) = x for every double (-0 + -0 = -0); NOTE x + 0 is NOT x (x=-0)', fn: e => isNum(e[2], -0) ? e[1] : isNum(e[1], -0) ? e[2] : null, samples: rx => [['add', rx.n(), rx.c(-0)], ['add', rx.c(-0), rx.n()]] },
  { id: 'sub_zero', ops: ['sub'], reason: 'x - (+0) = x for every double (-0 - 0 = -0); NOTE x - (-0) is NOT x', fn: e => isNum(e[2], 0) ? e[1] : null, samples: rx => [['sub', rx.n(), rx.c(0)]] },
  { id: 'add_to_sub', ops: ['add'], reason: 'x + (-y) = x - y in IEEE (subtraction is defined as adding the negation)', fn: e => e[2][0] === 'neg' ? mk(['sub', e[1], e[2][1]]) : e[1][0] === 'neg' ? mk(['sub', e[2], e[1][1]]) : null, samples: rx => [['add', rx.n(), ['neg', rx.n()]], ['add', ['neg', rx.n()], rx.n()], ['add', ['neg', rx.n()], ['neg', rx.n()]]] },
  { id: 'div_one', ops: ['div'], reason: 'x/1 = x', fn: e => isNum(e[2], 1) ? e[1] : null, samples: rx => [['div', rx.n(), rx.c(1)]] },
  { id: 'div_negone', ops: ['div'], reason: 'x/(-1) = -x', fn: e => isNum(e[2], -1) ? mk(['neg', e[1]]) : null, samples: rx => [['div', rx.n(), rx.c(-1)]] },
  { id: 'neg_out_mul', ops: ['mul'], reason: '(-a)*b = -(a*b) (sign symmetry of IEEE multiplication)', fn: e => e[1][0] === 'neg' ? mk(['neg', mk(['mul', e[1][1], e[2]])]) : e[2][0] === 'neg' ? mk(['neg', mk(['mul', e[1], e[2][1]])]) : null, samples: rx => [['mul', ['neg', rx.n()], rx.n()], ['mul', rx.n(), ['neg', rx.n()]]] },
  { id: 'neg_out_div', ops: ['div'], reason: '(-a)/b = -(a/b) = a/(-b)', fn: e => e[1][0] === 'neg' ? mk(['neg', mk(['div', e[1][1], e[2]])]) : e[2][0] === 'neg' ? mk(['neg', mk(['div', e[1], e[2][1]])]) : null, samples: rx => [['div', ['neg', rx.n()], rx.n()], ['div', rx.n(), ['neg', rx.n()]]] },
  { id: 'floor_floor', ops: ['floor'], reason: 'floor(floor(x)) = floor(x)', fn: e => e[1][0] === 'floor' ? e[1] : null, samples: rx => [['floor', ['floor', rx.n()]]] },
  { id: 'floor_int', ops: ['floor'], reason: 'floor of slen, llen, sindex (always whole numbers) is the same value', fn: e => (e[1][0] === 'slen' || e[1][0] === 'llen' || e[1][0] === 'sindex') ? e[1] : null, samples: rx => [['floor', ['slen', rx.s()]], ['floor', ['llen', rx.l()]], ['floor', ['sindex', rx.s(), rx.s()]]] },
  { id: 'lt_self', ops: ['lt'], reason: 'x<x is false (numbers incl. NaN, and strings)', fn: e => K(e[1]) === K(e[2]) ? FALSE : null, samples: rx => { const a = rx.n(), s = rx.s(); return [['lt', a, a, 'num'], ['lt', s, s, 'str']]; } },
  { id: 'eq_self_str', ops: ['eq'], reason: 's===s is true for strings (NOT for numbers: NaN)', fn: e => tagT(e) === 'str' && K(e[1]) === K(e[2]) ? TRUE : null, samples: rx => { const s = rx.s(); return [['eq', s, s, 'str']]; } },
  { id: 'cmp_nan', ops: ['lt', 'eq'], reason: 'any comparison with a NaN literal is false', fn: e => (isNum(e[1]) && Number.isNaN(lv(e[1]))) || (isNum(e[2]) && Number.isNaN(lv(e[2]))) ? FALSE : null, samples: rx => [['lt', rx.n(), rx.c(NaN), 'num'], ['lt', rx.c(NaN), rx.n(), 'num'], ['eq', rx.n(), rx.c(NaN), 'num']] },
  { id: 'eq_sort', ops: ['eq'], reason: '=== is symmetric; operands sorted by key', fn: e => K(e[1]) > K(e[2]) ? mk(['eq', e[2], e[1], e[3]]) : null, samples: rx => [['eq', rx.n(), rx.n(), 'num'], ['eq', rx.s(), rx.s(), 'str']] },
  { id: 'lt_neg', ops: ['lt'], reason: '-a < -b iff b < a (exact, NaN false both sides)', fn: e => tagT(e) === 'num' && e[1][0] === 'neg' && e[2][0] === 'neg' ? mk(['lt', e[2][1], e[1][1], 'num']) : null, samples: rx => [['lt', ['neg', rx.n()], ['neg', rx.n()], 'num']] },
  { id: 'eq_neg', ops: ['eq'], reason: '-a === -b iff a === b', fn: e => tagT(e) === 'num' && e[1][0] === 'neg' && e[2][0] === 'neg' ? mk(['eq', e[1][1], e[2][1], 'num']) : null, samples: rx => [['eq', ['neg', rx.n()], ['neg', rx.n()], 'num']] },
  // ----- strings
  { id: 'cat_empty', ops: ['cat'], reason: 's+"" = s and ""+s = s', fn: e => (isStr(e[2]) && lv(e[2]) === '') ? e[1] : (isStr(e[1]) && lv(e[1]) === '') ? e[2] : null, samples: rx => [['cat', rx.s(), rx.c('')], ['cat', rx.c(''), rx.s()]] },
  { id: 'cat_assoc', ops: ['cat'], reason: 'string concatenation is associative; made right-nested', fn: e => e[1][0] === 'cat' ? mk(['cat', e[1][1], mk(['cat', e[1][2], e[2]])]) : null, samples: rx => [['cat', ['cat', rx.s(), rx.s()], rx.s()]] },
  { id: 'cat_lits', ops: ['cat'], reason: 'adjacent string literals are joined', fn: e => (isStr(e[1]) && e[2][0] === 'cat' && isStr(e[2][1])) ? mk(['cat', L((lv(e[1]) as string) + (lv(e[2][1]) as string)), e[2][2]]) : null, samples: rx => [['cat', rx.c('a'), ['cat', rx.c('\u0000'), rx.s()]]] },
  { id: 'slen_cat', ops: ['slen'], reason: 'length of a concatenation is the sum of the lengths (exact small integers)', fn: e => e[1][0] === 'cat' ? mk(['add', mk(['slen', e[1][1]]), mk(['slen', e[1][2]])]) : null, samples: rx => [['slen', ['cat', rx.s(), rx.s()]]] },
  { id: 'sindex_self', ops: ['sindex'], reason: 's.indexOf(s) = 0 and s.indexOf("") = 0', fn: e => K(e[1]) === K(e[2]) || (isStr(e[2]) && lv(e[2]) === '') ? L(0) : null, samples: rx => { const s = rx.s(); return [['sindex', s, s], ['sindex', rx.s(), rx.c('')]]; } },
  { id: 'slice_same', ops: ['slice'], reason: 'slice(s,i,i) is "" (both ends convert the same way)', fn: e => K(e[2]) === K(e[3]) ? L('') : null, samples: rx => { const i = rx.n(); return [['slice', rx.s(), i, i]]; } },
  { id: 'slice_full', ops: ['slice'], reason: 'slice(s,0,Infinity) and slice(s,0,slen(s)) are s; slice("",i,j) is ""', fn: e => (isNum(e[2], 0) || isNum(e[2], -0)) && (isNum(e[3], Infinity) || (e[3][0] === 'slen' && K(e[3][1]) === K(e[1]))) ? e[1] : (isStr(e[1]) && lv(e[1]) === '') ? L('') : null, samples: rx => { const s = rx.s(); return [['slice', s, rx.c(0), rx.c(Infinity)], ['slice', s, rx.c(-0), ['slen', s]], ['slice', s, rx.c(0), ['slen', s]], ['slice', rx.c(''), rx.n(), rx.n()]]; } },
  { id: 'sat_empty', ops: ['sat'], reason: '"".charAt(i) = ""', fn: e => isStr(e[1]) && lv(e[1]) === '' ? L('') : null, samples: rx => [['sat', rx.c(''), rx.n()]] },
  // ----- lists and records
  { id: 'get_rec', ops: ['get'], reason: 'field of a record literal is that field (the other fields are pure and total)', fn: e => e[1][0] === 'rec' ? (e[1][1] as [string, E][]).find(p => p[0] === e[2])![1] : null, samples: rx => [['get', ['rec', [['a', rx.n()], ['b', rx.s()]]], 'a', 'num'], ['get', ['rec', [['a', rx.n()], ['b', rx.s()]]], 'b', 'str']] },
  { id: 'llen_list', ops: ['llen'], reason: 'length of a list literal is its element count', fn: e => e[1][0] === 'list' ? L(e[1].length - 2) : null, samples: rx => [['llen', ['list', 'num', rx.n(), rx.n()]], ['llen', ['list', 'num']]] },
  { id: 'llen_lcat', ops: ['llen'], reason: 'length of lcat = sum of lengths', fn: e => e[1][0] === 'lcat' ? mk(['add', mk(['llen', e[1][1]]), mk(['llen', e[1][2]])]) : null, samples: rx => [['llen', ['lcat', rx.l(), rx.l()]]] },
  { id: 'llen_map', ops: ['llen'], reason: 'map keeps the length (body pure and total)', fn: e => e[1][0] === 'map' ? mk(['llen', e[1][1]]) : null, samples: rx => [['llen', ['map', rx.l(), '@0', ['add', ['var', '@0', 'num'], rx.c(1)]]]] },
  { id: 'lget_lit', ops: ['lget'], reason: 'lget on a list literal with a literal index: that element when 0<=i<n and i whole, else the default', fn: e => e[1][0] === 'list' && isNum(e[2]) ? ((i: number) => Number.isInteger(i) && i >= 0 && i < e[1].length - 2 ? e[1][2 + i] : e[3])(lv(e[2]) as number) : null, samples: rx => [['lget', ['list', 'num', rx.n(), rx.n()], rx.c(1), rx.n()], ['lget', ['list', 'num', rx.n(), rx.n()], rx.c(2), rx.n()], ['lget', ['list', 'num', rx.n()], rx.c(-0), rx.n()], ['lget', ['list', 'num', rx.n()], rx.c(0.5), rx.n()], ['lget', ['list', 'num', rx.n()], rx.c(NaN), rx.n()]] },
  { id: 'lget_badidx', ops: ['lget'], reason: 'lget with a literal index that is negative or not a whole number gives the default, for any list', fn: e => isNum(e[2]) && !(Number.isInteger(lv(e[2]) as number) && (lv(e[2]) as number) >= 0) ? e[3] : null, samples: rx => [['lget', rx.l(), rx.c(-1), rx.n()], ['lget', rx.l(), rx.c(0.5), rx.n()], ['lget', rx.l(), rx.c(NaN), rx.n()], ['lget', rx.l(), rx.c(-Infinity), rx.n()], ['lget', rx.l(), rx.c(-0), rx.n()], ['lget', rx.l(), rx.c(2), rx.n()]] },
  { id: 'lcat_empty', ops: ['lcat'], reason: 'lcat with an empty list literal is the other side', fn: e => (e[2][0] === 'list' && e[2].length === 2) ? e[1] : (e[1][0] === 'list' && e[1].length === 2) ? e[2] : null, samples: rx => [['lcat', rx.l(), ['list', 'num']], ['lcat', ['list', 'num'], rx.l()]] },
  { id: 'lcat_lists', ops: ['lcat'], reason: 'two list literals join into one', fn: e => (e[1][0] === 'list' && e[2][0] === 'list') ? ['list', e[1][1], ...e[1].slice(2), ...e[2].slice(2)] : null, samples: rx => [['lcat', ['list', 'num', rx.n()], ['list', 'num', rx.n(), rx.n()]]] },
  { id: 'lcat_assoc', ops: ['lcat'], reason: 'list concatenation is associative; made right-nested', fn: e => e[1][0] === 'lcat' ? mk(['lcat', e[1][1], mk(['lcat', e[1][2], e[2]])]) : null, samples: rx => [['lcat', ['lcat', rx.l(), rx.l()], rx.l()]] },
  { id: 'map_id', ops: ['map'], reason: 'map(l, x => x) = l', fn: e => e[3][0] === 'var' && e[3][1] === e[2] ? e[1] : null, samples: rx => [['map', rx.l(), '@0', ['var', '@0', 'num']]] },
  { id: 'map_unroll', ops: ['map'], reason: 'map over a list literal (up to 6 elements): body with x replaced by each element', fn: e => e[1][0] === 'list' && e[1].length - 2 <= 6 ? mk(['list', '?', ...e[1].slice(2).map((x: E) => nrm(subst(e[3], new Map([[e[2], x]]))))]) : null, samples: rx => [['map', ['list', 'num', rx.n(), rx.n()], '@0', ['add', ['var', '@0', 'num'], rx.c(1)]], ['map', ['list', 'num'], '@0', ['var', '@0', 'num']]] },
  { id: 'map_lcat', ops: ['map'], reason: 'map distributes over lcat', fn: e => e[1][0] === 'lcat' ? mk(['lcat', mk(['map', e[1][1], e[2], e[3]]), mk(['map', e[1][2], e[2], e[3]])]) : null, samples: rx => [['map', ['lcat', rx.l(), rx.l()], '@0', ['neg', ['var', '@0', 'num']]]] },
  { id: 'map_map', ops: ['map'], reason: 'map(map(l,f),g) = map(l, g after f) (both pure and total)', fn: e => e[1][0] === 'map' && e[1][2] === e[2] ? mk(['map', e[1][1], e[2], nrm(subst(e[3], new Map([[e[2], e[1][3]]])))]) : null, samples: rx => [['map', ['map', rx.l(), '@0', ['add', ['var', '@0', 'num'], rx.c(1)]], '@0', ['mul', ['var', '@0', 'num'], rx.c(2)]]] },
  { id: 'filter_const', ops: ['filter'], reason: 'filter with body true keeps all, with body false keeps none', fn: e => isLit(e[3]) ? (lv(e[3]) ? e[1] : ['list', '?']) : null, samples: rx => [['filter', rx.l(), '@0', rx.c(true)], ['filter', rx.l(), '@0', rx.c(false)]] },
  { id: 'filter_filter', ops: ['filter'], reason: 'filter(filter(l,a),b) = filter(l, a and b)', fn: e => e[1][0] === 'filter' && e[1][2] === e[2] ? mk(['filter', e[1][1], e[2], mk(['if', e[1][3], e[3], FALSE])]) : null, samples: rx => [['filter', ['filter', rx.l(), '@0', ['lt', ['var', '@0', 'num'], rx.c(3), 'num']], '@0', ['lt', rx.c(-1), ['var', '@0', 'num'], 'num']]] },
  { id: 'fold_empty_acc', ops: ['fold'], reason: 'fold whose body returns the accumulator unchanged gives init; fold over a list literal (up to 4 elements) is unrolled', fn: e => (e[5][0] === 'var' && e[5][1] === e[3]) ? e[2] : e[1][0] === 'list' && e[1].length - 2 <= 4 ? e[1].slice(2).reduce((acc: E, x: E) => nrm(subst(e[5], new Map([[e[3], acc], [e[4], x]]))), e[2]) : null, samples: rx => [['fold', rx.l(), rx.c(0), '@0', '@1', ['var', '@0', 'num'], 'num'], ['fold', ['list', 'num', rx.n(), rx.n()], rx.n(), '@0', '@1', ['add', ['var', '@0', 'num'], ['var', '@1', 'num']], 'num'], ['fold', ['list', 'num'], rx.n(), '@0', '@1', ['add', ['var', '@0', 'num'], ['var', '@1', 'num']], 'num']] },
  // ----- more rules (added after looking at UNKNOWN cases)
  { id: 'nn_lt_lit', ops: ['lt'], reason: 'N = slen or llen is a whole number >= 0: N<c iff N<ceil(c); false if c<=0; true if c=Infinity; N<1 iff N===0', fn: e => { if (e[3] !== 'num' || !nnInt(e[1]) || !isNum(e[2])) return null; const c = lv(e[2]) as number; if (Number.isNaN(c)) return null; if (c <= 0) return FALSE; if (c === Infinity) return TRUE; const k = Math.ceil(c); if (k === 1) return mk(['eq', L(0), e[1], 'num']); return k === c ? null : mk(['lt', e[1], L(k), 'num']); }, samples: rx => [['lt', ['slen', rx.s()], rx.c(0.5), 'num'], ['lt', ['llen', rx.l()], rx.c(1), 'num'], ['lt', ['llen', rx.l()], rx.c(2.5), 'num'], ['lt', ['slen', rx.s()], rx.c(-0), 'num'], ['lt', ['slen', rx.s()], rx.c(Infinity), 'num'], ['lt', ['slen', rx.s()], rx.c(-3), 'num'], ['lt', ['llen', rx.l()], rx.c(3), 'num']] },
  { id: 'nn_lt_lit_rev', ops: ['lt'], reason: 'N = slen or llen (whole, >=0): c<N iff floor(c)<N; true if c<0; false if c=Infinity; 0<N iff not N===0', fn: e => { if (e[3] !== 'num' || !nnInt(e[2]) || !isNum(e[1])) return null; const c = lv(e[1]) as number; if (Number.isNaN(c)) return null; if (c < 0) return TRUE; if (c === Infinity) return FALSE; const k = Math.floor(c); if (k === 0) return mk(['if', mk(['eq', L(0), e[2], 'num']), FALSE, TRUE]); return k === c ? null : mk(['lt', L(k), e[2], 'num']); }, samples: rx => [['lt', rx.c(0), ['slen', rx.s()], 'num'], ['lt', rx.c(-0), ['llen', rx.l()], 'num'], ['lt', rx.c(0.5), ['llen', rx.l()], 'num'], ['lt', rx.c(-0.5), ['slen', rx.s()], 'num'], ['lt', rx.c(2.5), ['slen', rx.s()], 'num'], ['lt', rx.c(Infinity), ['slen', rx.s()], 'num'], ['lt', rx.c(-Infinity), ['slen', rx.s()], 'num'], ['lt', rx.c(1), ['llen', rx.l()], 'num']] },
  { id: 'nn_eq_lit', ops: ['eq'], reason: 'N = slen or llen is a whole number >= 0: N===c is false if c is negative, fractional or infinite; N===-0 is N===0', fn: e => { if (e[3] !== 'num') return null; const [n, c0] = nnInt(e[1]) ? [e[1], e[2]] : nnInt(e[2]) ? [e[2], e[1]] : [null, null]; if (!n || !isNum(c0)) return null; const c = lv(c0) as number; if (Number.isNaN(c)) return null; if (!Number.isInteger(c) || c < 0) return FALSE; return Object.is(c, -0) ? mk(['eq', L(0), n, 'num']) : null; }, samples: rx => [['eq', ['slen', rx.s()], rx.c(-1), 'num'], ['eq', rx.c(0.5), ['llen', rx.l()], 'num'], ['eq', ['slen', rx.s()], rx.c(-0), 'num'], ['eq', ['llen', rx.l()], rx.c(Infinity), 'num'], ['eq', ['llen', rx.l()], rx.c(2), 'num']] },
  { id: 'add_self', ops: ['add'], reason: 'x+x = 2*x exactly in IEEE (doubling is exact; NaN, zeros, overflow agree)', fn: e => K(e[1]) === K(e[2]) ? mk(['mul', L(2), e[1]]) : null, samples: rx => { const a = rx.n(); return [['add', a, a]]; } },
  { id: 'sub_lit', ops: ['sub'], reason: 'a - c = a + (-c) in IEEE (c a literal other than +0)', fn: e => isNum(e[2]) && !isNum(e[2], 0) ? mk(['add', e[1], L(-(lv(e[2]) as number))]) : null, samples: rx => [['sub', rx.n(), rx.c(-1)], ['sub', rx.n(), rx.c(-0)], ['sub', rx.n(), rx.c(NaN)], ['sub', rx.n(), rx.c(2.5)], ['sub', rx.n(), rx.c(Infinity)]] },
  { id: 'sat_lit', ops: ['sat'], reason: 'charAt(i) with literal i: i is truncated first (NaN->0, -0->0); a negative i gives ""', fn: e => { if (!isNum(e[2])) return null; const i = lv(e[2]) as number, t = toIntJS(i); if (t < 0) return L(''); return (t !== i || Object.is(i, -0)) ? mk(['sat', e[1], L(t)]) : null; }, samples: rx => [['sat', rx.s(), rx.c(0.5)], ['sat', rx.s(), rx.c(-1)], ['sat', rx.s(), rx.c(-0)], ['sat', rx.s(), rx.c(NaN)], ['sat', rx.s(), rx.c(-0.5)], ['sat', rx.s(), rx.c(2.9)], ['sat', rx.s(), rx.c(-Infinity)], ['sat', rx.s(), rx.c(Infinity)]] },
  { id: 'slice_lit', ops: ['slice'], reason: 'slice indices that are literals are truncated first (NaN->0, -0->0, fractions cut toward 0)', fn: e => { const f = (x: E): E => { if (!isNum(x)) return x; const i = lv(x) as number, t = toIntJS(i); return (t !== i || Object.is(i, -0)) ? L(t) : x; }; const a = f(e[2]), b = f(e[3]); return a !== e[2] || b !== e[3] ? mk(['slice', e[1], a, b]) : null; }, samples: rx => [['slice', rx.s(), rx.c(0.5), rx.n()], ['slice', rx.s(), rx.n(), rx.c(-1.5)], ['slice', rx.s(), rx.c(-0), rx.c(NaN)], ['slice', rx.s(), rx.c(-0.5), rx.c(2.7)], ['slice', rx.s(), rx.n(), rx.c(-Infinity)]] },
  { id: 'fold_const_body', ops: ['fold'], reason: 'fold whose body ignores the accumulator and the element gives init for an empty list, else the body', fn: e => !mentions(e[5], new Set([e[3], e[4]])) ? mk(['if', mk(['eq', L(0), mk(['llen', e[1]]), 'num']), e[2], e[5]]) : null, samples: rx => [['fold', rx.l(), rx.n(), '@0', '@1', rx.c(7), 'num'], ['fold', rx.l(), rx.b(), '@0', '@1', rx.c(false), 'bool'], ['fold', rx.l(), rx.s(), '@0', '@1', rx.s(), 'str']] },
];
const RBY = new Map<string, Rule[]>();
export function setRules(rs: Rule[]) { RBY.clear(); for (const r of rs) for (const o of r.ops) { if (!RBY.has(o)) RBY.set(o, []); RBY.get(o)!.push(r); } }
setRules(RULES);
export let USED: Record<string, number> = {};
export const resetUsed = () => { USED = {}; };

// ---------------------------------------------------------------- lifting ifs to the top (all ops pure + total)
// positions of children that may be lifted; lambda bodies only when the condition does not mention the lambda's variables
export function tryLift(e: E): E | null {
  const op = e[0]; if (op === 'if' || op === 'lit' || op === 'var') return null;
  const rebuild = (p: number, x: E): E => { const c = e.slice(); c[p] = x; return c; };
  const go = (p: number): E | null => { const x = e[p]; if (!Array.isArray(x) || x[0] !== 'if') return null; return mk(['if', x[1], mk(rebuild(p, x[2])), mk(rebuild(p, x[3]))]); };
  if (op === 'list') { for (let p = 2; p < e.length; p++) { const r = go(p); if (r) return r; } return null; }
  if (op === 'rec') {
    const fs = e[1] as [string, E][];
    for (let i = 0; i < fs.length; i++) if (fs[i][1][0] === 'if') { const x = fs[i][1]; const mkf = (y: E): E => ['rec', fs.map((q, j) => j === i ? [q[0], y] : q)]; return mk(['if', x[1], mk(mkf(x[2])), mk(mkf(x[3]))]); }
    return null;
  }
  if (op === 'map' || op === 'filter') {
    const r = go(1); if (r) return r;
    const b = e[3]; if (b[0] === 'if' && !mentions(b[1], new Set([e[2]]))) return go(3);
    return null;
  }
  if (op === 'fold') {
    for (const p of [1, 2]) { const r = go(p); if (r) return r; }
    const b = e[5]; if (b[0] === 'if' && !mentions(b[1], new Set([e[3], e[4]]))) return go(5);
    return null;
  }
  for (let p = 1; p < e.length; p++) { const r = go(p); if (r) return r; }
  return null;
}
export const LIFT_RULE: Rule = { id: 'lift_if', ops: [], reason: 'op(..., if(c,a,b), ...) = if(c, op(..a..), op(..b..)) because every op is pure and total (inside map/filter/fold bodies only when c does not mention the lambda variables)', fn: tryLift };

export function mk(e: E): E {
  tick();
  const rs = RBY.get(e[0]);
  if (rs) for (const r of rs) { const x = r.fn(e); if (x) { USED[r.id] = (USED[r.id] ?? 0) + 1; return x; } }
  const l = tryLift(e); if (l) { USED['lift_if'] = (USED['lift_if'] ?? 0) + 1; return l; }
  return e;
}
export function nrm(e: E): E {
  tick();
  switch (e[0]) {
    case 'lit': case 'var': return e;
    case 'map': case 'filter': return mk([e[0], nrm(e[1]), e[2], canon(nrm(e[3]), new Set([e[2]]))]);
    case 'fold': return mk(['fold', nrm(e[1]), nrm(e[2]), e[3], e[4], canon(nrm(e[5]), new Set([e[3], e[4]])), e[6]]);
    case 'rec': return mk(['rec', (e[1] as [string, E][]).map(([f, x]) => [f, nrm(x)])]);
    case 'list': return mk(['list', e[1], ...e.slice(2).map(nrm)]);
    default: return mk(e.map((x: any, i: number) => i > 0 && Array.isArray(x) ? nrm(x) : x));
  }
}

// ---------------------------------------------------------------- decision tree: atoms, facts, Shannon expansion
const isBoolLeaf = (e: E): boolean => e[0] === 'lt' || e[0] === 'le' || e[0] === 'eq' || (e[0] === 'var' && e[2] === 'bool') || (e[0] === 'get' && e[3] === 'bool') || (e[0] === 'fold' && e[6] === 'bool');
function expandBool(t: E): E { if (t[0] === 'if') return ['if', t[1], expandBool(t[2]), expandBool(t[3])]; if (t[0] !== 'lit' && isBoolLeaf(t)) return ['if', t, TRUE, FALSE]; return t; }
function atomsOf(t: E, out: Map<string, E>) { if (t[0] === 'if') { out.set(K(t[1]), t[1]); atomsOf(t[2], out); atomsOf(t[3], out); } }
type Env = { m: Map<string, { c: E; v: boolean }> };
const selfAtom = (a: E): E => ['eq', a, a, 'num'];
const mkEq = (a: E, b: E, T: string): E => K(a) <= K(b) ? ['eq', a, b, T] : ['eq', b, a, T];
const nanLit = (x: E) => isNum(x) && Number.isNaN(lv(x));
export function deduce(c: E, env: Env): boolean | undefined {
  const d = env.m.get(K(c)); if (d) return d.v;
  const g = (x: E) => env.m.get(K(x))?.v;
  const nonNaN = (x: E): boolean => (isNum(x) && !Number.isNaN(lv(x))) || g(selfAtom(x)) === true || [...env.m.values()].some(({ c: cc, v }) => v && (cc[0] === 'lt' || (cc[0] === 'eq' && K(cc[1]) !== K(cc[2]))) && cc[3] === 'num' && (K(cc[1]) === K(x) || K(cc[2]) === K(x)));
  const isNaNx = (x: E): boolean => nanLit(x) || g(selfAtom(x)) === false;
  const tri = (a: E, b: E, T: string) => T === 'str' || (nonNaN(a) && nonNaN(b));
  if (c[0] === 'lt') {
    const [, a, b, T] = c;
    if (g(['lt', b, a, T]) === true || g(mkEq(a, b, T)) === true) return false;
    if (T === 'num' && (isNaNx(a) || isNaNx(b))) return false;
    if (g(['lt', b, a, T]) === false && g(mkEq(a, b, T)) === false && tri(a, b, T)) return true;
  } else if (c[0] === 'eq') {
    const [, a, b, T] = c;
    if (K(a) === K(b)) { if (T === 'num' && nonNaN(a)) return true; return undefined; }
    if (g(['lt', a, b, T]) === true || g(['lt', b, a, T]) === true) return false;
    if (T === 'num' && (isNaNx(a) || isNaNx(b))) return false;
    if (g(['lt', a, b, T]) === false && g(['lt', b, a, T]) === false && tri(a, b, T)) return true;
  }
  return undefined;
}
function restrict(t: E, env: Env): E {
  if (t[0] !== 'if') return t;
  const d = deduce(t[1], env); if (d !== undefined) return restrict(d ? t[2] : t[3], env);
  const a = restrict(t[2], env), b = restrict(t[3], env); return K(a) === K(b) ? a : ['if', t[1], a, b];
}
function substOf(a: E, v: boolean): [string, E] | null {   // a fact that lets us replace a variable by a literal
  if (a[0] === 'var' && a[2] === 'bool') return [a[1], v ? TRUE : FALSE];
  if (a[0] === 'eq' && v && (a[3] === 'str' || a[3] === 'num')) {
    const [x, y] = isLit(a[1]) ? [a[2], a[1]] : [a[1], a[2]];
    if (x[0] === 'var' && isLit(y)) { const k = lv(y); if (typeof k === 'string' || (typeof k === 'number' && !Number.isNaN(k) && k !== 0)) return [x[1], y]; }
  }
  if (a[0] === 'eq' && v && a[3] === 'num') {
    const [x, y] = isNum(a[1], 0) ? [a[2], a[1]] : isNum(a[2], 0) ? [a[1], a[2]] : [null, null];
    if (x && isNum(y, 0) && x[1] && Array.isArray(x[1]) && x[1][0] === 'var') { if (x[0] === 'slen') return [x[1][1], L('')]; if (x[0] === 'llen') return [x[1][1], ['list', '?']]; }
  }
  return null;
}
type Ex = { v: string; atom: E };
function S(t: E, env: Env, bound: Set<string>, extras: E[], depth: number): E {
  tick(); if (depth > 60) throw new Error(GIVEUP);
  const r = restrict(t, env);
  const cands = new Map<string, E>(); atomsOf(r, cands);
  for (const x of extras) { const k = K(x); if (cands.has(k) || env.m.has(k) || deduce(x, env) !== undefined) continue; const s = substOf(x, true); if (s && mentions(r, new Set([s[0]]))) cands.set(k, x); }
  if (cands.size === 0) return r;
  const dep = (x: E) => mentions(x, bound) ? 1 : 0;
  const a = [...cands.values()].sort((p, q) => dep(p) - dep(q) || (K(p) < K(q) ? -1 : K(p) > K(q) ? 1 : 0))[0];
  const branch = (v: boolean): E | null => {
    const m = new Map(env.m); m.set(K(a), { c: a, v });
    let t2 = r; const s = substOf(a, v);
    if (s) {
      const sm = new Map<string, E>([[s[0], s[1]]]);
      for (const { c, v: vv } of env.m.values()) { const c2 = nrm(subst(c, sm)); if (isLit(c2) && lv(c2) !== vv) return null; }
      t2 = expandBool(nrm(subst(r, sm)));
    }
    return S(t2, { m }, bound, extras, depth + 1);
  };
  const hi = branch(true), lo = branch(false);
  if (!hi) return lo!; if (!lo) return hi;
  return K(hi) === K(lo) ? hi : ['if', a, hi, lo];
}
export function canon(t: E, bound: Set<string>, extras: E[] = []): E { return S(expandBool(t), { m: new Map() }, bound, extras, 0); }

// ---------------------------------------------------------------- prover
export type Verdict = { v: 'PROVEN-EQUAL' | 'PROVEN-DIFFERENT' | 'UNKNOWN'; why?: string; witness?: V[]; ka?: string; kb?: string; ms?: number };
function extraAtoms(t: E, out: Map<string, E>) { if (t[0] === 'if') { const a = t[1]; if (substOf(a, true) && a[0] === 'eq') out.set(K(a), a); extraAtoms(t[2], out); extraAtoms(t[3], out); } }
export function normalForm(pa: E, pb: E): [E, E] {
  const na = nrm(pa), nb = nrm(pb); const ex = new Map<string, E>(); extraAtoms(na, ex); extraAtoms(nb, ex); const xs = [...ex.values()];
  return [canon(na, new Set(), xs), canon(nb, new Set(), xs)];
}
export function normOne(p: Prog): E { return canon(nrm(prepProg(p)), new Set()); }
export function tryProve(A: Prog, B: Prog): { equal: boolean; ka?: string; kb?: string; err?: string; na?: E; nb?: E } {
  ticks = 0;
  try {
    const pa = prepProg(A), pb = prepProg(B);
    const [ca, cb] = normalForm(pa, pb);
    return { equal: K(ca) === K(cb), ka: K(ca), kb: K(cb), na: ca, nb: cb };
  } catch (e: any) { return { equal: false, err: e.message === GIVEUP ? 'giveup' : String(e.message).slice(0, 120) }; }
}
// the normal form as a program (so both evaluators can run it)
export const nfProg = (A: Prog, body: E): Prog => ({ params: A.params, ret: A.ret, body });
