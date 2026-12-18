// r8/ts/print8.ts: PRINT core programs (concept-graph realisations, core expressions) to a typed RUST CRATE WITH MODULES.
// - every function is a real `pub fn` / `fn` with real types: f64, bool, Text (UTF-16), Vec<T>, structs (records); calls between functions stay calls
// - lambdas (map / filter / fold) are closures; the meaning of every idea comes from the jsrt crate (JavaScript meaning)
// - architecture: one module per cluster (given group, e.g. the original file, else the call structure); public fns = used by other modules or by the tests,
//   private helpers inside; record types in types.rs
// - readable names: functions from the original name (READ) or derived from the concept (what the body does); variables from the original parameter names
//   or from their role and type (never ids like q693)
// This file reads only the core program (never an original source text).
export type T = 'num' | 'bool' | 'str' | 'null' | 'absent' | { list: T } | { rec: [string, T][] } | { sum: T[] };
export type E = any[];
export type Fn = { name: string; params: [string, T][]; ret: T; body: E; id: number; narrow?: number[]; anyT?: T; human?: string; group?: string; root?: boolean };
export class PrintCant extends Error {}

const KW = new Set(['as', 'break', 'const', 'continue', 'crate', 'else', 'enum', 'extern', 'false', 'fn', 'for', 'if', 'impl', 'in', 'let', 'loop', 'match', 'mod', 'move', 'mut', 'pub', 'ref', 'return', 'self', 'Self', 'static', 'struct', 'super', 'trait', 'true', 'type', 'unsafe', 'use', 'where', 'while', 'async', 'await', 'dyn', 'abstract', 'become', 'box', 'do', 'final', 'macro', 'override', 'priv', 'typeof', 'unsized', 'virtual', 'yield', 'try', 'gen', 'union']);
const RESERVED = new Set(['t', 'tu', 'lget', 'lcat', 'Text', 'Vec', 'Some', 'None', 'Ok', 'Err', 'Option', 'Result', 'String', 'f64', 'bool', 'main', 'std', 'core', 'jsrt', 'types', 'crate', 'Dec', 'Enc', 'Parser']);
export const tkey = (t: T): string => typeof t === 'string' ? t : 'sum' in t ? 'U<' + t.sum.map(tkey).join('|') + '>' : 'list' in t ? 'L<' + tkey(t.list) + '>' : 'R{' + t.rec.map(([f, u]) => f + ':' + tkey(u)).join(',') + '}';
const isCopy = (t: T) => t === 'num' || t === 'bool';
const BORROW = process.env.E100 === '1';
const isList = (t: T) => typeof t === 'object' && 'list' in t;
const isSum = (t: T): t is { sum: T[] } => typeof t === 'object' && 'sum' in t;
const MARK = (t: T) => t === 'null' || t === 'absent';
// a sum of ONE marker (null or absent) and one other member prints as Option<X> (None = the marker); every other sum is an enum
export const optForm = (t: { sum: T[] }) => t.sum.length === 2 && t.sum.filter(MARK).length === 1 && !isSum(t.sum.find(m => !MARK(m))!) ? { marker: t.sum.find(MARK) as string, other: t.sum.find(m => !MARK(m))! } : null;
const TAGOF = (t: T): string => t === 'num' || t === 'str' || t === 'bool' || t === 'null' || t === 'absent' ? t : 'list' in t ? 'list' : 'rec';
export const snake = (n: string) => {
  let m = n.replace(/([a-z0-9])([A-Z])/g, '$1_$2').replace(/[^A-Za-z0-9_]/g, '_').toLowerCase().replace(/_+/g, '_').replace(/^_|_$/g, '');
  if (m === '') m = 'item'; if (/^[0-9]/.test(m)) m = 'n_' + m; return m;
};
const generated = (n: string) => /^(f\d+(_\d+)*|q\d+\w*|[xavp]\d*(_\d+)*|_c\d+.*|v\d+|tmp\d*|item\d*)$/.test(n);

// readable name of a function from what it does (when READ gave no name)
const VERB: Record<string, string> = { add: 'add', sub: 'subtract', mul: 'multiply', div: 'divide', mod: 'remainder', neg: 'negate', floor: 'floor', lt: 'is_less', le: 'is_at_most', eq: 'is_equal', not: 'not', and: 'both', or: 'either', cat: 'concat', slen: 'length', slice: 'slice', sindex: 'index_of', sat: 'char_at', llen: 'count', lget: 'get_or', lcat: 'append', map: 'map', filter: 'filter', fold: 'fold', rec: 'make_record', get: 'field', list: 'make_list', if: 'choose', lit: 'constant', var: 'identity' };
const TW = (t: T): string => t === 'num' ? 'number' : t === 'bool' ? 'flag' : t === 'str' ? 'text' : t === 'null' || t === 'absent' ? t : 'sum' in t ? 'any' : 'list' in t ? TW(t.list) + '_list' : 'record';
function describe(f: Fn, nameOf: (id: number) => string): string {
  let e = f.body; while (e[0] === 'let') e = e[3];
  let v = VERB[e[0]] ?? 'compute';
  if (e[0] === 'call') v = 'via_' + nameOf(e[1]);
  else if (['add', 'sub', 'mul', 'div', 'mod'].includes(e[0])) { const l = e.slice(1).find((x: any) => x[0] === 'lit' && typeof x[1] === 'number'); if (l) v += '_' + (l[1] < 0 ? 'neg' : '') + String(Math.abs(l[1])).replace(/[^0-9a-z]/g, '_'); }
  return v + '_' + TW(f.ret);
}
function usesName(e: any, n: string): boolean { if (!Array.isArray(e)) return false; if (e[0] === 'lit') return false; if (e[0] === 'var') return e[1] === n; if (e[0] === 'rec') return (e[1] as any[]).some(p => usesName(p[1], n)); return e.some(x => Array.isArray(x) && usesName(x, n)); }
type Ctx = Map<string, { t: T; rn: string; ref?: boolean }>;

export class Module {
  recs = new Map<string, { name: string; t: { rec: [string, T][] } }>();
  tryInto = ''; uid = 0;
  narrows = new Map<string, { to: T; method: string }>();
  narrowName(t: T): string { if (isSum(t)) { const o = optForm(t); return o ? 'optional_' + this.narrowName(o.other) : snake(this.sums.get(tkey(t))!.name); } return t === 'num' ? 'number' : t === 'str' ? 'text' : t === 'bool' ? 'flag' : typeof t === 'object' && 'list' in t ? TW(t) : snake(this.recs.get(tkey(t))?.name ?? 'record'); }
  sums = new Map<string, { name: string; t: { sum: T[] }; variants: string[]; needFrom: Set<number> }>();
  fns = new Map<number, Fn>();
  rustName = new Map<number, string>();     // function id -> rust identifier
  calls = new Set<number>();
  curMod = ''; modOf = new Map<number, string>(); methods = new Set<number>();
  usesJ = new Set<string>(); usesRec = new Set<string>();
  accJ = new Set<string>(); accR = new Set<string>();
  rt(t: T): string {
    if (t === 'num') return 'f64'; if (t === 'bool') return 'bool'; if (t === 'str') { this.usesJ.add('Text'); return 'Text'; }
    if (t === 'null' || t === 'absent') throw new PrintCant('sort ' + t + ' outside a sum');
    if ('sum' in t) {
      const o = optForm(t); if (o) return 'Option<' + this.rt(o.other) + '>';
      const k = tkey(t); let r = this.sums.get(k);
      if (!r) {
        const vn = (m: T): string => m === 'num' ? 'Num' : m === 'str' ? 'Str' : m === 'bool' ? 'Bool' : m === 'null' ? 'Null' : m === 'absent' ? 'Absent' : 'list' in m ? (typeof m.list === 'string' ? m.list[0].toUpperCase() + m.list.slice(1) : 'Inner') + 'List' : 'Rec' + m.rec.map(([f]) => f[0].toUpperCase() + f.slice(1)).join('');
        const ANY = t.sum.length === 8; const nm0 = ANY ? 'Any' : t.sum.length <= 3 ? t.sum.map(vn).join('Or') : 'OneOf' + t.sum.length;
        let nm = nm0, c = 2; const taken = new Set([...this.sums.values()].map(x => x.name)); while (taken.has(nm) || RESERVED.has(nm)) nm = nm0 + c++;
        r = { name: nm, t, variants: t.sum.map(vn), needFrom: new Set<number>() }; this.sums.set(k, r);
        for (const m of t.sum) if (!MARK(m)) this.rt(m);
      }
      this.usesRec.add(r.name); return r.name;
    }
    if ('list' in t) return 'Vec<' + this.rt(t.list) + '>';
    const k = tkey(t); let r = this.recs.get(k);
    if (!r) {
      for (const [f] of t.rec) if (!/^[a-z_][a-z0-9_]*$/.test(f) || KW.has(f)) throw new PrintCant('record field name ' + f);
      let nm = 'Rec' + t.rec.map(([f]) => f[0].toUpperCase() + f.slice(1)).join(''); let c = 2; const taken = new Set([...this.recs.values()].map(x => x.name)); const base = nm; while (taken.has(nm)) nm = base + c++;
      r = { name: nm, t }; this.recs.set(k, r);
      for (const [, u] of t.rec) this.rt(u);
    }
    this.usesRec.add(r.name);
    return r.name;
  }
  pt(t: T): string { if (isCopy(t)) return this.rt(t); if (typeof t === 'object' && 'list' in t) return '&[' + this.rt(t.list) + ']'; return '&' + this.rt(t); }
  numLit(v: number): { s: string; atom: boolean } {
    if (Number.isNaN(v)) return { s: 'f64::NAN', atom: true };
    if (v === Infinity) return { s: 'f64::INFINITY', atom: true };
    if (v === -Infinity) return { s: 'f64::NEG_INFINITY', atom: false };
    if (Object.is(v, -0)) return { s: '-0.0_f64', atom: false };
    let s = String(v).replace('e+', 'e'); if (/^-?\d+$/.test(s)) s += '.0';
    return v < 0 ? { s: s + '_f64', atom: false } : { s: s + '_f64', atom: true };
  }
  strLit(s: string): string {
    let ascii = true; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); if (c < 32 || c > 126) { ascii = false; break; } }
    if (ascii) { this.usesJ.add('t'); return 't("' + s.replace(/\\/g, '\\\\').replace(/"/g, '\\"') + '")'; }
    const u: string[] = []; for (let i = 0; i < s.length; i++) u.push('0x' + s.charCodeAt(i).toString(16)); this.usesJ.add('tu'); return 'tu(&[' + u.join(', ') + '])';
  }
  // pick a readable, unused variable name
  bind(coreName: string, t: T, role: 'param' | 'item' | 'acc' | 'let', ctx: Ctx, paramIdx = 0): string {
    const taken = new Set<string>([...ctx.values()].map(v => v.rn.replace(/^_/, ''))); for (const f of this.rustName.values()) taken.add(f);
    let base: string;
    if (!generated(coreName)) base = snake(coreName);
    else if (role === 'acc') base = 'acc';
    else if (role === 'item') base = t === 'num' ? 'value' : t === 'str' ? 'text' : t === 'bool' ? 'flag' : typeof t === 'object' && 'list' in t ? 'inner' : 'entry';
    else if (role === 'let') base = t === 'num' ? 'amount' : t === 'str' ? 'piece' : t === 'bool' ? 'check' : typeof t === 'object' && 'list' in t ? 'parts' : 'part';
    else base = t === 'num' ? ['x', 'y', 'z', 'w'][paramIdx] ?? 'number' : t === 'str' ? 'text' : t === 'bool' ? 'flag' : typeof t === 'object' && 'list' in t ? 'items' : isSum(t) ? 'value' : 'record';
    if (KW.has(base) || RESERVED.has(base)) base += '_';
    let n = base, c = 2; while (taken.has(n)) n = base + c++;
    return n;
  }
  bindU(coreName: string, t: T, role: 'param' | 'item' | 'acc' | 'let', ctx: Ctx, scope: E): string { const rn = this.bind(coreName, t, role, ctx); return usesName(scope, coreName) ? rn : '_' + rn; }
  P(e: E, ctx: Ctx): { s: string; t: T; atom: boolean } {
    const A = (x: E) => { const r = this.P(x, ctx); return r.atom ? r.s : '(' + r.s + ')'; };
    const S = (x: E) => this.P(x, ctx).s;
    const ty = (x: E) => this.P(x, ctx).t;
    const vn = (x: E) => { const v = ctx.get(x[1]); if (!v) throw new PrintCant('unbound ' + x[1]); return v.rn; };
    const REF = (x: E): string => x[0] === 'var' ? (ctx.get(x[1])?.ref ? '' : '&') + vn(x) : '&' + A(x);
    const RECV = (x: E) => x[0] === 'var' ? vn(x) : A(x);
    const mk = (s: string, t: T, atom = true) => ({ s, t, atom });
    const need = (a: T, b: T, w: string) => { if (tkey(a) !== tkey(b)) throw new PrintCant('type mismatch in ' + w + ': ' + tkey(a) + ' vs ' + tkey(b)); };
    const iter = (x: E, el: T) => `${RECV(x)}.iter()${isCopy(el) ? '.copied()' : ''}`;
    const body = (b: { s: string; stmts: string[] }) => b.stmts.length ? '{ ' + b.s + ' }' : b.s;
    switch (e[0]) {
      case 'lit': {
        let v = e[1];
        if (v && typeof v === 'object' && '$num' in v) v = v.$num === '-0' ? -0 : Number(v.$num);
        else if (v && typeof v === 'object' && 'num' in v) v = v.num;
        if (typeof v === 'number') { const l = this.numLit(v); return mk(l.s, 'num', l.atom); }
        if (typeof v === 'boolean') return mk(String(v), 'bool');
        if (typeof v === 'string') return mk(this.strLit(v), 'str');
        throw new PrintCant('literal of kind ' + typeof v);
      }
      case 'var': { const v = ctx.get(e[1]); if (!v) throw new PrintCant('unbound ' + e[1]); if (MARK(v.t)) return mk('()', v.t); this.rt(v.t); return mk(isCopy(v.t) ? v.rn : v.rn + (BORROW && v.ref && isList(v.t) ? '.to_vec()' : '.clone()'), v.t); }
      case 'let': { const b = this.block(e, ctx); return mk(b.s, b.t, false); }
      case 'add': case 'sub': case 'mul': case 'div': case 'mod': {
        need(ty(e[1]), 'num', e[0]); need(ty(e[2]), 'num', e[0]);
        const op = { add: '+', sub: '-', mul: '*', div: '/', mod: '%' }[e[0] as string]; return mk(`${A(e[1])} ${op} ${A(e[2])}`, 'num', false);
      }
      case 'neg': need(ty(e[1]), 'num', 'neg'); return mk('-' + A(e[1]), 'num', false);
      case 'floor': need(ty(e[1]), 'num', 'floor'); return mk(A(e[1]) + '.floor()', 'num');
      case 'lt': case 'le': {
        const a = ty(e[1]); need(ty(e[2]), a, e[0]);
        if (a === 'num') return mk(`${A(e[1])} ${e[0] === 'lt' ? '<' : '<='} ${A(e[2])}`, 'bool', false);
        if (a === 'str') return mk(`${RECV(e[1])}.${e[0]}(${REF(e[2])})`, 'bool');
        throw new PrintCant('compare of ' + tkey(a));
      }
      case 'eq': {
        const a = ty(e[1]); need(ty(e[2]), a, 'eq'); if (typeof a !== 'string') throw new PrintCant('eq of ' + tkey(a));
        return mk(`${A(e[1])} == ${A(e[2])}`, 'bool', false);
      }
      case 'not': need(ty(e[1]), 'bool', 'not'); return mk('!' + A(e[1]), 'bool', false);
      case 'and': case 'or': need(ty(e[1]), 'bool', e[0]); need(ty(e[2]), 'bool', e[0]); return mk(`${A(e[1])} ${e[0] === 'and' ? '&&' : '||'} ${A(e[2])}`, 'bool', false);
      case 'if': {
        need(ty(e[1]), 'bool', 'if'); const a = this.block(e[2], ctx), b = this.block(e[3], ctx); need(a.t, b.t, 'if branches');
        return mk(`if ${S(e[1])} { ${a.s} } else { ${b.s} }`, a.t, false);
      }
      case 'cat': need(ty(e[1]), 'str', 'cat'); need(ty(e[2]), 'str', 'cat'); return mk(`${RECV(e[1])}.concat(${REF(e[2])})`, 'str');
      case 'slen': need(ty(e[1]), 'str', 'slen'); return mk(`${RECV(e[1])}.len() as f64`, 'num', false);
      case 'slice': need(ty(e[1]), 'str', 'slice'); need(ty(e[2]), 'num', 'slice'); need(ty(e[3]), 'num', 'slice'); return mk(`${RECV(e[1])}.slice(${S(e[2])}, ${S(e[3])})`, 'str');
      case 'sindex': need(ty(e[1]), 'str', 'sindex'); need(ty(e[2]), 'str', 'sindex'); return mk(`${RECV(e[1])}.index_of(${REF(e[2])})`, 'num');
      case 'sat': need(ty(e[1]), 'str', 'sat'); need(ty(e[2]), 'num', 'sat'); return mk(`${RECV(e[1])}.at(${S(e[2])})`, 'str');
      case 'list': {
        const el: T = e[1]; const lt: T = { list: el }; const R = this.rt(el);
        for (let i = 2; i < e.length; i++) need(ty(e[i]), el, 'list item');
        return mk(e.length === 2 ? `Vec::<${R}>::new()` : `vec![${e.slice(2).map(S).join(', ')}]`, lt);
      }
      case 'llen': { const a = ty(e[1]); if (typeof a === 'string' || !('list' in a)) throw new PrintCant('llen'); return mk(`${RECV(e[1])}.len() as f64`, 'num', false); }
      case 'lget': {
        const a = ty(e[1]); if (typeof a === 'string' || !('list' in a)) throw new PrintCant('lget'); need(ty(e[2]), 'num', 'lget'); need(ty(e[3]), a.list, 'lget');
        this.usesJ.add('lget'); return mk(`lget(${REF(e[1])}, ${S(e[2])}, ${S(e[3])})`, a.list);
      }
      case 'lcat': { const a = ty(e[1]); if (typeof a === 'string' || !('list' in a)) throw new PrintCant('lcat'); need(ty(e[2]), a, 'lcat'); this.usesJ.add('lcat'); return mk(`lcat(${S(e[1])}, ${S(e[2])})`, a); }
      case 'map': case 'filter': {
        const a = ty(e[1]); if (typeof a === 'string' || !('list' in a)) throw new PrintCant(e[0]);
        const rn = this.bindU(e[2], a.list, 'item', ctx, e[3]); const c2 = new Map(ctx); c2.set(e[2], { t: a.list, rn, ref: !isCopy(a.list) });
        const b = this.block(e[3], c2);
        if (e[0] === 'map') {
          if (e[3][0] === 'var' && e[3][1] === e[2]) return mk(`${RECV(e[1])}${BORROW ? '.to_vec()' : '.clone()'}`, a);   // map(x => x) is a copy
          const R = this.rt(b.t);
          return mk(`${iter(e[1], a.list)}.map(|${rn}| ${body(b)}).collect::<Vec<${R}>>()`, { list: b.t });
        }
        need(b.t, 'bool', 'filter body'); const R = this.rt(a.list);
        if (isCopy(a.list)) return mk(`${RECV(e[1])}.iter().copied().filter(|&${rn}| ${body(b)}).collect::<Vec<${R}>>()`, a);
        return mk(`${RECV(e[1])}.iter().filter(|&${rn}| ${body(b)}).cloned().collect::<Vec<${R}>>()`, a);
      }
      case 'fold': {
        const a = ty(e[1]); if (typeof a === 'string' || !('list' in a)) throw new PrintCant('fold');
        const ti = ty(e[2]); const an = this.bindU(e[3], ti, 'acc', ctx, e[5]); const c1 = new Map(ctx); c1.set(e[3], { t: ti, rn: an });
        const xn = this.bindU(e[4], a.list, 'item', c1, e[5]); const c2 = new Map(c1); c2.set(e[4], { t: a.list, rn: xn, ref: !isCopy(a.list) });
        const b = this.block(e[5], c2); need(b.t, ti, 'fold body');
        return mk(`${iter(e[1], a.list)}.fold(${S(e[2])}, |${an}: ${this.rt(ti)}, ${xn}: ${isCopy(a.list) ? '' : '&'}${this.rt(a.list)}| ${body(b)})`, ti);
      }
      case 'foldn': case 'somen': case 'everyn': case 'findin': {
        need(ty(e[1]), 'num', e[0]); const u = ++this.uid; const lim = `limit_${u}`;
        const head = `{ let ${lim}: f64 = ${S(e[1])}; (0u64..).map(|i| i as f64).take_while(|&i| i < ${lim})`;
        if (e[0] === 'foldn') {
          const ti = ty(e[2]); const an = this.bindU(e[3], ti, 'acc', ctx, e[5]); const c1 = new Map(ctx); c1.set(e[3], { t: ti, rn: an });
          const xn = this.bindU(e[4], 'num', 'item', c1, e[5]); const c2 = new Map(c1); c2.set(e[4], { t: 'num', rn: xn });
          const b = this.block(e[5], c2); need(b.t, ti, 'foldn body');
          return mk(`${head}.fold(${S(e[2])}, |${an}: ${this.rt(ti)}, ${xn}: f64| ${body(b)}) }`, ti, false);
        }
        const xn = this.bindU(e[2], 'num', 'item', ctx, e[3]); const c2 = new Map(ctx); c2.set(e[2], { t: 'num', rn: xn });
        const b = this.block(e[3], c2); need(b.t, 'bool', e[0] + ' body');
        if (e[0] === 'somen') return mk(`${head}.any(|${xn}: f64| ${body(b)}) }`, 'bool', false);
        if (e[0] === 'everyn') return mk(`${head}.all(|${xn}: f64| ${body(b)}) }`, 'bool', false);
        return mk(`${head}.position(|${xn}: f64| ${body(b)}).map_or(-1.0, |p| p as f64) }`, 'num', false);
      }
      case 'foldc': case 'somec': case 'everyc': case 'findic': {
        need(ty(e[1]), 'str', e[0]); const u = ++this.uid; const tx = `src_text_${u}`; const ix = `idx_${u}`;
        const head = `{ let ${tx} = ${S(e[1])}; (0..${tx}.len())`;
        if (e[0] === 'foldc') {
          const ti = ty(e[2]); const an = this.bindU(e[3], ti, 'acc', ctx, e[5]); const c1 = new Map(ctx); c1.set(e[3], { t: ti, rn: an });
          const xn = this.bindU(e[4], 'str', 'item', c1, e[5]); const c2 = new Map(c1); c2.set(e[4], { t: 'str', rn: xn });
          const b = this.block(e[5], c2); need(b.t, ti, 'foldc body');
          return mk(`${head}.fold(${S(e[2])}, |${an}: ${this.rt(ti)}, ${ix}: usize| { let ${xn} = ${tx}.at(${ix} as f64); ${b.s} }) }`, ti, false);
        }
        const xn = this.bindU(e[2], 'str', 'item', ctx, e[3]); const c2 = new Map(ctx); c2.set(e[2], { t: 'str', rn: xn });
        const b = this.block(e[3], c2); need(b.t, 'bool', e[0] + ' body');
        const clo = `|${ix}: usize| { let ${xn} = ${tx}.at(${ix} as f64); ${b.s} }`;
        if (e[0] === 'somec') return mk(`${head}.any(${clo}) }`, 'bool', false);
        if (e[0] === 'everyc') return mk(`${head}.all(${clo}) }`, 'bool', false);
        return mk(`${head}.position(${clo}).map_or(-1.0, |p| p as f64) }`, 'num', false);
      }
      case 'some': case 'every': case 'findi': case 'find': {
        const a = ty(e[1]); if (typeof a === 'string' || !('list' in a)) throw new PrintCant(e[0]);
        const rn = this.bindU(e[2], a.list, 'item', ctx, e[3]); const c2 = new Map(ctx); c2.set(e[2], { t: a.list, rn, ref: !isCopy(a.list) });
        const b = this.block(e[3], c2); need(b.t, 'bool', e[0] + ' body'); const pat = isCopy(a.list) ? '&' + rn : rn;
        const it = `${RECV(e[1])}.iter()`;
        if (e[0] === 'some') return mk(`${it}.any(|${pat}| ${body(b)})`, 'bool', true);
        if (e[0] === 'every') return mk(`${it}.all(|${pat}| ${body(b)})`, 'bool', true);
        if (e[0] === 'findi') return mk(`${it}.position(|${pat}| ${body(b)}).map_or(-1.0, |p| p as f64)`, 'num', true);
        need(ty(e[4]), a.list, 'find default'); const u = ++this.uid;
        return mk(`{ let list_${u} = ${S(e[1])}; match list_${u}.iter().position(|${pat}| ${body(b)}) { Some(p) => list_${u}[p].clone(), None => ${S(e[4])} } }`, a.list, false);
      }
      case 'rec': {
        const fs = (e[1] as [string, E][]).map(([f, x]) => [f, this.P(x, ctx)] as const);
        const t: T = { rec: fs.map(([f, r]) => [f, r.t] as [string, T]) }; const R = this.rt(t);
        return mk(`${R} { ${fs.map(([f, r]) => r.s === f ? f : f + ': ' + r.s).join(', ')} }`, t);
      }
      case 'get': {
        const a = ty(e[1]); if (typeof a === 'string' || !('rec' in a)) throw new PrintCant('get'); const f = a.rec.find(p => p[0] === e[2]); if (!f) throw new PrintCant('field ' + e[2]);
        this.rt(a); const base = e[1][0] === 'var' ? vn(e[1]) : A(e[1]);
        return mk(`${base}.${e[2]}` + (isCopy(f[1]) ? '' : '.clone()'), f[1]);
      }
      case 'nullv': return mk('()', 'null');
      case 'absv': return mk('()', 'absent');
      case 'up': {
        const target: T = e[2]; if (!target || !isSum(target)) throw new PrintCant('up without a sum target');
        const it = ty(e[1]); const k = tkey(it); const idx = target.sum.findIndex(m => tkey(m) === k);
        if (idx < 0) throw new PrintCant('up: ' + k + ' is not a member of ' + tkey(target));
                const o = optForm(target); const R = this.rt(target);
        if (o) return MARK(it) ? mk(`None::<${this.rt(o.other)}>`, target) : mk(`Some(${S(e[1])})`, target);
        const sm = this.sums.get(tkey(target))!; const vn = sm.variants[idx];
        if (MARK(it)) return mk(`${sm.name}::${vn}`, target);
        // an empty list is the FIRST list member in JavaScript (no tag): inject through the helper when the target has an earlier list member
        const firstList = target.sum.findIndex(m => typeof m === 'object' && 'list' in m);
        if (process.env.NOCANON !== '1' && typeof it === 'object' && 'list' in it && firstList >= 0 && firstList < idx) { sm.needFrom.add(idx); return mk(`${R}::from_${snake(vn)}(${S(e[1])})`, target); }
        return mk(`${sm.name}::${vn}(${S(e[1])})`, target);
      }
      case 'typeis': {
        const xt = ty(e[2]); const tag: string = e[1];
        if (!isSum(xt)) return mk(String(TAGOF(xt) === tag), 'bool');
        const x = e[2][0] === 'var' ? vn(e[2]) : A(e[2]); const o = optForm(xt);
        if (o) return tag === o.marker ? mk(`${x}.is_none()`, 'bool') : TAGOF(o.other) === tag ? mk(`${x}.is_some()`, 'bool') : mk('false', 'bool');
        this.rt(xt); const sm = this.sums.get(tkey(xt))!;
        const vs = xt.sum.map((m, i) => [m, sm.variants[i]] as const).filter(([m]) => TAGOF(m) === tag).map(([m, v]) => sm.name + '::' + v + (MARK(m) ? '' : '(_)'));
        if (vs.length === 0) return mk('false', 'bool');
        return mk(`matches!(${x}, ${vs.join(' | ')})`, 'bool');
      }
      case 'case': {
        const st = ty(e[1]); if (!isSum(st)) throw new PrintCant('case on a non-sum');
        const brs = e[2] as [string, string, E][]; if (brs.length !== st.sum.length || brs.some(([k_], i) => k_ !== tkey(st.sum[i]))) throw new PrintCant('case branches differ from the members');
        this.rt(st); const o = optForm(st); const sm = o ? null : this.sums.get(tkey(st))!;
        const sv = e[1][0] === 'var' ? ctx.get(e[1][1]) : undefined;
        const own = !sv; const scr = sv ? (sv.ref ? sv.rn : '&' + sv.rn) : S(e[1]); const AMP = own ? '' : '&';
        let rt0: T | null = null; const arms: string[] = [];
        brs.forEach(([, nm, be], i) => {
          const m = st.sum[i]; const c2 = new Map(ctx); let pat: string;
          if (MARK(m)) { c2.set(nm, { t: m, rn: '()' }); pat = o ? AMP + 'None' : `${AMP}${sm!.name}::${sm!.variants[i]}`; }
          else {
            const rn = this.bindU(nm, m, 'let', ctx, be); c2.set(nm, { t: m, rn, ref: !own && !isCopy(m) });
            pat = o ? (isCopy(m) ? `${AMP}Some(${rn})` : `Some(${rn})`) : (isCopy(m) ? `${AMP}${sm!.name}::${sm!.variants[i]}(${rn})` : `${sm!.name}::${sm!.variants[i]}(${rn})`);
          }
          const b = this.block(be, c2); if (rt0 === null) rt0 = b.t; else need(rt0, b.t, 'case branches');
          arms.push(`${pat} => ${body(b)},`);
        });
        return mk(`match ${scr} { ${arms.join(' ')} }`, rt0!, false);
      }
      case 'call': {
        const f = this.fns.get(e[1]); if (!f) throw new PrintCant('call of unknown function ' + e[1]);
        const args = e.slice(2); if (args.length !== f.params.length) throw new PrintCant('call arity');
        args.forEach((x: E, i: number) => need(ty(x), f.params[i][1], 'call arg ' + i));
        this.calls.add(e[1]);
        const cm = this.modOf.get(f.id); const pre = cm && cm !== this.curMod ? `crate::${cm}::` : '';
        if (this.methods.has(f.id)) { const a0 = args[0]; const rv = a0[0] === 'var' ? vn(a0) : '(' + S(a0) + ')'; return mk(`${rv}.${this.rustName.get(f.id)}(${args.slice(1).map((x: E, i: number) => !isCopy(f.params[i + 1][1]) ? REF(x) : S(x)).join(', ')})`, f.ret); }
        return mk(`${pre}${this.rustName.get(f.id)}(${args.map((x: E, i: number) => BORROW && !isCopy(f.params[i][1]) ? REF(x) : S(x)).join(', ')})`, f.ret);
      }
    }
    throw new PrintCant('idea ' + e[0] + ' has no printer');
  }
  block(e: E, ctx: Ctx): { s: string; t: T; stmts: string[]; tail: string } {
    let c = new Map(ctx); const stmts: string[] = [];
    while (e[0] === 'let') {
      const a = this.P(e[2], c); this.rt(a.t); const rn = this.bindU(e[1], a.t, 'let', c, e[3]);
      c = new Map(c); c.set(e[1], { t: a.t, rn }); stmts.push(`let ${rn} = ${a.s};`); e = e[3];
    }
    const r = this.P(e, c); return { s: [...stmts, r.s].join(' '), t: r.t, stmts, tail: r.s };
  }
  fnSrc(f: Fn, isPub: boolean): string {
    this.calls = new Set();
    const ctx: Ctx = new Map(); const ps: string[] = [];
    const isM = this.methods.has(f.id);
    const pre: string[] = [];
    f.params.forEach(([n, t], i) => { const nar = !!f.narrow?.includes(i); const t0 = nar ? f.anyT! : t; let rn = this.bind(n, t0, 'param', ctx, f.params.slice(0, i).filter(p => p[1] === 'num').length); if (!usesName(f.body, n)) rn = '_' + rn; if (isM && i === 0) rn = 'self'; ctx.set(n, { t, rn, ref: !nar && BORROW && !isCopy(t) }); this.rt(t0); if (nar) { this.rt(t); this.rt(f.anyT!); const mt = 'try_into_' + this.narrowName(t); this.narrows.set(tkey(t), { to: t, method: mt }); pre.push(rn + '|' + mt); } ps.push(isM && i === 0 ? '&self' : `${rn}: ${BORROW && !nar ? this.pt(t0) : this.rt(t0)}`); });
    let body = f.body; const guards: string[] = [];
    for (;;) {
      if (body[0] === 'if' && body[2][0] === 'throw') { const g = this.P(body[1], ctx); if (tkey(g.t) !== 'bool') throw new PrintCant('guard not bool'); guards.push(g.s); body = body[3]; }
      else if (body[0] === 'if' && body[3][0] === 'throw') { const g = this.P(body[1], ctx); if (tkey(g.t) !== 'bool') throw new PrintCant('guard not bool'); guards.push('!(' + g.s + ')'); body = body[2]; }
      else break;
    }
    const failing = guards.length > 0;
    const b = this.block(body, ctx); if (tkey(b.t) !== tkey(f.ret)) throw new PrintCant('return type of ' + f.name + ': ' + tkey(b.t) + ' vs ' + tkey(f.ret));
    const body0 = [...guards.map(g => `if ${g} { return Err(JsErr("TypeError")); }`), ...b.stmts, (f.narrow || failing) ? `Ok(${b.tail})` : b.tail].join('\n    ');
    const pre2 = pre.map(x => { const [rn, mt] = x.split('|'); return rn.startsWith('_') || !new RegExp('\\b' + rn + '\\b').test(body0) ? `${rn}.${mt}()?;` : `let ${rn} = ${rn}.${mt}()?;`; });
    const code = [...pre2, body0].join('\n    ');
    const doc = `/// ${f.human ? 'From `' + f.human + '`. ' : ''}(${f.params.map(([, t]) => TW(t)).join(', ')}) -> ${TW(f.ret)}\n`;
    for (let i = 0; i < ps.length; i++) { const nm = ps[i].split(':')[0]; if (!nm.startsWith('_') && !nm.startsWith('&') && !new RegExp('\\b' + nm + '\\b').test(code)) ps[i] = '_' + ps[i]; }
    return `${doc}${isPub ? 'pub ' : ''}fn ${this.rustName.get(f.id)}(${ps.join(', ')}) -> ${(f.narrow || failing) ? 'JsResult<' + this.rt(f.ret) + '>' : this.rt(f.ret)} {\n    ${code}\n}\n`;
  }
  structSrc(): string {
    let o = '//! Record and sum types of the project.\nuse jsrt::{Dec, Enc, Parser, Text};\n\n';
    if (this.recs.size === 0 && this.sums.size === 0) return '//! Record types of the project (none in this project).\n';
    for (const { name, t, variants, needFrom } of this.sums.values()) {
      const pay = (m: T) => MARK(m) ? '' : '(' + this.rt(m) + ')';
      o += `/// One of: ${t.sum.map(tkey).join(' | ')} (a JavaScript value with a type test; \`Null\` and \`Absent\` are the two missing-value kinds).\n#[derive(Clone, Debug, PartialEq)]\npub enum ${name} {\n${t.sum.map((m, i) => `    ${variants[i]}${pay(m)},`).join('\n')}\n}\n\n`;
      const fl = t.sum.findIndex(m => typeof m === 'object' && 'list' in m);
      if (needFrom.size) o += `impl ${name} {\n${[...needFrom].map(i => `    /// A list that is empty counts as the first list member (JavaScript has no tag on \`[]\`).\n    pub fn from_${snake(variants[i])}(items: ${this.rt(t.sum[i])}) -> Self {\n        if items.is_empty() { ${name}::${variants[fl]}(Vec::new()) } else { ${name}::${variants[i]}(items) }\n    }\n`).join('\n')}}\n\n`;
      o += `impl Dec for ${name} {\n    fn dec(p: &mut Parser) -> Self {\n        let k = p.peek();\n        p.eat(k);\n        match k {\n${t.sum.map((m, i) => `            b'${i}' => ${name}::${variants[i]}${MARK(m) ? '' : `(<${this.rt(m)} as Dec>::dec(p))`},`).join('\n')}\n            _ => panic!("wire: bad tag"),\n        }\n    }\n}\n\n`;
      o += `impl Enc for ${name} {\n    fn enc(&self, o: &mut String) {\n        match self {\n${t.sum.map((m, i) => MARK(m) ? `            ${name}::${variants[i]} => o.push('${i}'),` : `            ${name}::${variants[i]}(x) => {\n                o.push('${i}');\n                x.enc(o);\n            }`).join('\n')}\n        }\n    }\n}\n\n`;
    }
    for (const { name, t } of this.recs.values()) {
      o += `#[derive(Clone, Debug, PartialEq)]\npub struct ${name} {\n${t.rec.map(([f, u]) => `    pub ${f}: ${this.rt(u)},`).join('\n')}\n}\n\n`;
      o += `impl Dec for ${name} {\n    fn dec(p: &mut Parser) -> Self {\n        p.eat(b'{');\n${t.rec.map(([f, u], i) => `${i ? "        p.eat(b',');\n" : ''}        let ${f} = <${this.rt(u)} as Dec>::dec(p);\n`).join('')}        p.eat(b'}');\n        ${name} { ${t.rec.map(([f]) => f).join(', ')} }\n    }\n}\n\n`;
      o += `impl Enc for ${name} {\n    fn enc(&self, o: &mut String) {\n        o.push('{');\n${t.rec.map(([f], i) => `${i ? "        o.push(',');\n" : ''}        self.${f}.enc(o);\n`).join('')}        o.push('}');\n    }\n}\n\n`;
    }
    for (const { to, method } of this.narrows.values()) {
      const A = [...this.sums.values()].find(x => x.t.sum.length === 8)!; const R = this.rt(to);
      const tgtSum = isSum(to) ? to : null; const o = tgtSum ? optForm(tgtSum) : null; const sm = tgtSum && !o ? this.sums.get(tkey(tgtSum))! : null;
      const firstL = tgtSum ? tgtSum.sum.findIndex(m => typeof m === 'object' && 'list' in m) : -1;
      const wrap = (idx: number): string => o ? `Some(x)` : `${sm!.name}::${sm!.variants[idx]}(x)`;
      const arms: string[] = [];
      A.t.sum.forEach((m, j) => {
        const v = `${A.name}::${A.variants[j]}`; const mark = MARK(m); const k = tkey(m);
        let ok: string | null = null;
        if (!tgtSum) ok = tkey(to) === k ? 'x' : null;
        else { const idx = tgtSum.sum.findIndex(q => tkey(q) === k); if (idx >= 0) ok = mark ? (o ? 'None' : `${sm!.name}::${sm!.variants[idx]}`) : wrap(idx); }
        const listM = typeof m === 'object' && 'list' in m;
        if (listM && ok === null) { // an empty list is every list sort in JavaScript
          const tgtList = tgtSum ? firstL >= 0 : (typeof to === 'object' && 'list' in to);
          if (tgtList) arms.push(`            ${v}(x) if x.is_empty() => Ok(${tgtSum ? (o ? 'Some(Vec::new())' : `${sm!.name}::${sm!.variants[firstL]}(Vec::new())`) : 'Vec::new()'}),`);
        }
        if (ok !== null) arms.push(`            ${v}${mark ? '' : '(x)'} => Ok(${ok}),`);
      });
      this.tryInto = (this.tryInto ?? '') + `impl ${A.name} {\n    /// Failure as a value: a shape outside the accepted sort is a JavaScript exception, here \`Err\`.\n    pub fn ${method}(self) -> JsResult<${R}> {\n        match self {\n${arms.join('\n')}\n            _ => Err(JsErr("TypeError")),\n        }\n    }\n}\n\n`;
    }
    o += this.tryInto ?? '';
    if (this.tryInto) o = o.replace('use jsrt::{Dec, Enc, Parser', 'use jsrt::{Dec, Enc, JsErr, JsResult, Parser');
    if (!/\bText\b/.test(o.replace(/^use .*$/m, ''))) o = o.replace('use jsrt::{Dec, Enc, Parser, Text};', 'use jsrt::{Dec, Enc, Parser};');
    return o;
  }
}

// ---- project layout: modules, names, visibility
export type Out = { files: Record<string, string>; main: string; printed: Fn[]; cant: { name: string; why: string }[]; tree: string; path: Map<string, string>; shared?: Module };
export function printProject(fns: Fn[]): Out {
  // 1. which functions can be printed (fixpoint: a function that calls an unprintable one is unprintable)
  const bad = new Set<number>(); const cant: { name: string; why: string }[] = [];
  const trial = (f: Fn, fs: Fn[]) => { const m = new Module(); for (const g of fs) { m.fns.set(g.id, g); m.rustName.set(g.id, 'f' + g.id); } m.fnSrc(f, true); };
  for (let round = 0; round < 60; round++) {
    let changed = false; const good = fns.filter(f => !bad.has(f.id));
    for (const f of good) { try { trial(f, good); } catch (e: any) { if (!(e instanceof PrintCant)) throw e; bad.add(f.id); cant.push({ name: f.name, why: e.message }); changed = true; } }
    if (!changed) break;
  }
  const good = fns.filter(f => !bad.has(f.id)); const byId = new Map(good.map(f => [f.id, f]));
  const sortedFns = [...good].sort((a, b) => a.id - b.id);
  // 2. calls (from core expressions)
  const callsOf = new Map<number, Set<number>>(); const callers = new Map<number, Set<number>>();
  const walk = (e: any, out: Set<number>) => { if (!Array.isArray(e) || e[0] === 'lit') return; if (e[0] === 'call') out.add(e[1]); for (const x of e) if (Array.isArray(x)) walk(x, out); };
  for (const f of good) { const s = new Set<number>(); walk(f.body, s); callsOf.set(f.id, s); for (const c of s) (callers.get(c) ?? callers.set(c, new Set()).get(c)!).add(f.id); }
  // 3. draft names: given (original name), else derived from the concept
  const draft = new Map<number, string>(); const nameOf = (id: number) => draft.get(id) ?? 'f' + id;
  for (const f of sortedFns) if (f.human) draft.set(f.id, snake(f.human));
  for (const f of sortedFns) if (!f.human) draft.set(f.id, describe(f, nameOf));
  // 4. clusters: given group, else the call structure (connected parts; lone functions are grouped by result type)
  const parent = new Map<number, number>(); const find = (x: number): number => { while (parent.get(x) !== x) { parent.set(x, parent.get(parent.get(x)!)!); x = parent.get(x)!; } return x; };
  for (const f of good) parent.set(f.id, f.id);
  for (const f of good) if (!f.group) for (const c of callsOf.get(f.id)!) if (byId.has(c) && !byId.get(c)!.group) parent.set(find(f.id), find(c));
  const comp = new Map<number, Fn[]>(); for (const f of good) if (!f.group) (comp.get(find(f.id)) ?? comp.set(find(f.id), []).get(find(f.id))!).push(f);
  const clusterKey = new Map<number, string>(); const clusterName = new Map<string, string>();
  const PLACE = process.env.E101 === '1'; const methodIds = new Set<number>();
  if (PLACE) {   // E101: single-caller non-root helpers live in their caller's module (private); the rest are grouped by (first parameter sort, result sort), at most CAP per module
    const CAP = Number(process.env.CAP ?? 20);
    const owner = (f: Fn, seen: Set<number>): Fn => { const cs = callers.get(f.id); if (f.root || f.group || !cs || cs.size !== 1) return f; const c = byId.get([...cs][0])!; if (!c || c.id === f.id || seen.has(c.id)) return f; seen.add(f.id); return owner(c, seen); };
    const own = new Map<number, Fn>(); for (const f of sortedFns) if (!f.group) own.set(f.id, owner(f, new Set()));
    const pk = (f: Fn) => (f.params.length ? TW(f.params[0][1]) : 'no_input') + '_to_' + TW(f.ret);
    const cnt = new Map<string, number>(); const slot = new Map<number, string>();
    for (const f of sortedFns) if (!f.group && own.get(f.id) === f) { const k = pk(f); const n = cnt.get(k) ?? 0; cnt.set(k, n + 1); slot.set(f.id, k + '#' + Math.floor(n / CAP)); }
    const METH = process.env.E103 === '1';
    const recFirst = (f: Fn) => METH && !f.group && f.params.length > 0 && typeof f.params[0][1] === 'object' && 'rec' in f.params[0][1];
    for (const f of sortedFns) if (recFirst(f) && own.get(f.id) === f) { const t = f.params[0][1] as { rec: [string, T][] }; const key = 'm:' + tkey(t); clusterKey.set(f.id, key); clusterName.set(key, 'rec_' + t.rec.map(([n]) => snake(n)).join('_')); methodIds.add(f.id); }
    for (const f of sortedFns) if (!f.group && !methodIds.has(f.id)) { const o = own.get(f.id)!; if (methodIds.has(o.id)) { clusterKey.set(f.id, clusterKey.get(o.id)!); continue; } const sl = slot.get(o.id)!; const [k, i] = sl.split('#'); const key = 'p:' + sl; clusterKey.set(f.id, key); clusterName.set(key, snake(k) + (Number(i) ? '_' + (Number(i) + 1) : '')); }
  }
  for (const f of good) if (f.group) { clusterKey.set(f.id, 'g:' + f.group); clusterName.set('g:' + f.group, snake(f.group)); }
  const singles = new Map<string, Fn[]>();
  for (const [k, fs] of PLACE ? [] : comp) {
    if (fs.length === 1 && callsOf.get(fs[0].id)!.size === 0 && !callers.get(fs[0].id)?.size) { const nm = TW(fs[0].ret).replace('_list', 's') + '_functions'; if (!singles.has(nm)) singles.set(nm, []); singles.get(nm)!.push(fs[0]); }
    else { const root = fs.slice().sort((a, b) => (callers.get(a.id)?.size ?? 0) - (callers.get(b.id)?.size ?? 0) || b.id - a.id)[0]; const key = 'c:' + k; clusterName.set(key, snake(nameOf(root.id)) + '_group'); for (const f of fs) clusterKey.set(f.id, key); }
  }
  for (const [nm, fs] of singles) fs.forEach((f, i) => { const key = 's:' + nm + Math.floor(i / 25); clusterName.set(key, nm + (i >= 25 ? '_' + (1 + Math.floor(i / 25)) : '')); clusterKey.set(f.id, key); });
  const used = new Set<string>(); const finalName = new Map<string, string>();
  for (const key of [...new Set(sortedFns.map(f => clusterKey.get(f.id)!))]) { const base0 = clusterName.get(key)!; let base = KW.has(base0) || RESERVED.has(base0) ? base0 + '_mod' : base0; let n = base, c = 2; while (used.has(n)) n = base + '_' + c++; used.add(n); finalName.set(key, n); }
  const finalMod = new Map<number, string>(); for (const f of good) finalMod.set(f.id, finalName.get(clusterKey.get(f.id)!)!);
  // 5. function names: unique inside the module (and not equal to a module name: avoids path confusion)
  const rn = new Map<number, string>(); const taken = new Map<string, Set<string>>();
  for (const f of sortedFns) { const mod = finalMod.get(f.id)!; const s = taken.get(mod) ?? taken.set(mod, new Set()).get(mod)!; let base = draft.get(f.id)!; if (KW.has(base) || RESERVED.has(base)) base += '_'; let n = base, c = 2; while (s.has(n)) n = base + '_' + c++; s.add(n); rn.set(f.id, n); }
  // 6. visibility: pub if a test root, called from another module, or never called
  const isPub = new Map<number, boolean>();
  for (const f of good) { const cs = callers.get(f.id) ?? new Set<number>(); isPub.set(f.id, !!f.root || cs.size === 0 || [...cs].some(c => finalMod.get(c) !== finalMod.get(f.id))); }
  // 7. print module by module
  const mods = new Map<string, Fn[]>(); for (const f of sortedFns) { const m = finalMod.get(f.id)!; if (!mods.has(m)) mods.set(m, []); mods.get(m)!.push(f); }
  const shared = new Module();
  const files: Record<string, string> = {}; const path = new Map<string, string>(); let tree = 'crate gen8\n  types.rs  (record structs: ' + '#RECS' + ')\n';
  for (const [mname, fs] of mods) {
    const m = new Module(); m.recs = shared.recs; m.sums = shared.sums; m.narrows = shared.narrows; m.curMod = mname; m.modOf = finalMod; m.methods = methodIds; for (const f of good) { m.fns.set(f.id, f); m.rustName.set(f.id, rn.get(f.id)!); }
    const implBody = new Map<string, string[]>(); const srcs: string[] = []; const J = new Set<string>(); const R = new Set<string>();
    for (const f of fs) {
      m.usesJ = new Set(); m.usesRec = new Set(); let src = m.fnSrc(f, isPub.get(f.id)!);
      if (methodIds.has(f.id)) { const tn = m.rt(f.params[0][1]); const body = src.trimEnd().split('\n').map(l => '    ' + l).join('\n') + '\n'; (implBody.get(tn) ?? implBody.set(tn, []).get(tn)!).push(body); src = ''; }
      if (src) srcs.push(src);
      for (const x of m.usesJ) J.add(x); for (const x of m.usesRec) R.add(x);
      path.set(f.name, `${mname}::${rn.get(f.id)}`);
    }
    for (const [tn, bs] of implBody) srcs.unshift('impl ' + tn + ' {\n' + bs.join('\n') + '}\n');
    importsOf(srcs.join('\n'), new Map([...shared.recs, ...shared.sums] as any), J, R);
    let head = `//! Module \`${mname}\`: ${fs.length} concept(s); ${fs.filter(f => isPub.get(f.id)).length} public, ${fs.filter(f => !isPub.get(f.id)).length} private helper(s).\n`;
    if (J.size) head += `use jsrt::{${[...J].sort().join(', ')}};\n`;
    if (R.size) head += `use crate::types::{${[...R].sort().join(', ')}};\n`;
    files[`src/${mname}.rs`] = head + '\n' + srcs.join('\n');
    tree += `  ${mname}.rs  (${fs.length} fn: ${fs.filter(f => isPub.get(f.id)).length} pub, ${fs.filter(f => !isPub.get(f.id)).length} private)\n`;
  }
  // the harness may name record types no function signature printed yet
  for (const f of good) { shared.rt(f.ret); for (const [, t] of f.params) shared.rt(t); }
  files['src/types.rs'] = shared.structSrc(); tree = tree.replace('#RECS', String(shared.recs.size));
  files['src/lib.rs'] = `//! Generated by r8 print8.ts: a typed Rust crate (JavaScript meaning from the jsrt crate).\n//! \`types\` holds the record structs; every other module is one cluster of concepts.\n\npub mod types;\n${[...mods.keys()].map(m => `pub mod ${m};\n`).join('')}`;
  // 8. harness (only public functions)
  const arms = good.filter(f => isPub.get(f.id)).map(f => {
    const decs = f.params.map(([, t1], i) => { const t = f.narrow?.includes(i) ? f.anyT! : t1; return `let a${i} = { let mut p = Parser::new(args[${i}]); <${((nm: string[]) => nm.length ? shared.rt(t).replace(new RegExp('\b(' + nm.join('|') + ')\b', 'g'), 'gen8::types::$&') : shared.rt(t))([...shared.recs.values(), ...shared.sums.values()].map(x => x.name))} as Dec>::dec(&mut p) };`; }).join(' ');
    return `        "${f.name}" => { ${decs} let r = ${methodIds.has(f.id) ? 'a0.' + rn.get(f.id) + '(' + f.params.slice(1).map(([, t], i) => (!isCopy(t) ? '&a' : 'a') + (i + 1)).join(', ') + ')' : 'gen8::' + finalMod.get(f.id) + '::' + rn.get(f.id) + '(' + f.params.map(([, t], i) => (process.env.E100 === '1' && !isCopy(t) ? '&a' : 'a') + i).join(', ') + ')'}; let mut o = String::new(); r.enc(&mut o); o }`;
  }).join('\n');
  const main = `use jsrt::*;\nuse std::io::{BufRead, Write};\n\nfn run(id: &str, args: &[&str]) -> String {\n    let _ = args;\n    match id {\n${arms}\n        _ => panic!("unknown function"),\n    }\n}\n\nfn main() {\n    std::panic::set_hook(Box::new(|_| {}));\n    let stdin = std::io::stdin();\n    let out = std::io::stdout();\n    let mut w = std::io::BufWriter::new(out.lock());\n    for line in stdin.lock().lines() {\n        let line = line.unwrap();\n        if line.is_empty() { continue; }\n        let mut it = line.split(' ');\n        let id = it.next().unwrap().to_string();\n        let args: Vec<&str> = it.collect();\n        let r = std::panic::catch_unwind(|| run(&id, &args));\n        match r { Ok(s) => writeln!(w, "{}", s).unwrap(), Err(_) => writeln!(w, "PANIC").unwrap() }\n    }\n}\n`;
  return { files, main, printed: good, cant, tree, path, shared };
}

// which jsrt names and record types a module's source really uses (imports are built from the printed text, so none is unused)
function importsOf(body: string, recs: Map<string, { name: string }>, J: Set<string>, R: Set<string>) {
  J.clear(); R.clear(); const code = body.replace(/^\/\/\/.*$/gm, '');
  for (const nm of ['Text', 'lget', 'lcat', 'JsResult', 'JsErr']) if (code.split(/[^A-Za-z0-9_]/).includes(nm)) J.add(nm);
  if (/\bt\("/.test(code)) J.add('t');
  if (/\btu\(&/.test(code)) J.add('tu');
  for (const r of recs.values()) if (new RegExp('(?<![:A-Za-z0-9_])' + r.name + '(?![A-Za-z0-9_])').test(code)) R.add(r.name);
}
