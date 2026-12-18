// RS1 rewrite moves for the e-graph. Each rule has an id and a note on why it is exact (side conditions).
import { EG } from './egraph.mjs';
export const RO = 1, TOT = 2, BOOL = 4, NUM = 8, INT = 16, STR = 32, LIT = 64, PRIM = 128, NUL = 256;
const carry = (x) => x & (RO | TOT);
const decNum = (v) => v === 'NaN' ? NaN : v === 'Infinity' ? Infinity : v === '-Infinity' ? -Infinity : v === '-0' ? -0 : v;
const encNum = (r) => Object.is(r, -0) ? '-0' : Number.isNaN(r) ? 'NaN' : r === Infinity ? 'Infinity' : r === -Infinity ? '-Infinity' : r;
// ---- analysis: what is known about the value of a class (RO: no side effect, repeatable; TOT: cannot throw; BOOL/NUM/INT/STR: result kind)
export function analysis(eg, n, F) {
  const f = (i) => F[eg.find(n.ch[i])];
  const op = n.op; let r = 0;
  if (op === 'L') { r = RO | TOT; for (const c of n.ch) r &= (F[eg.find(c)] | ~3); return r & 3; }
  if (!op.startsWith('T:')) return 0;
  const tag = op.slice(2);
  const scal = (i) => { const s = eg.sc(n.ch[i]); return s ? s.v : undefined; };
  switch (tag) {
    case 'num': { const v = decNum(scal(0)); r = RO | TOT | NUM | PRIM; if (!Number.isNaN(v)) r |= LIT; if (Number.isInteger(v) && Math.abs(v) < 2 ** 31 && !Object.is(v, -0)) r |= INT; return r; }
    case 'str': return RO | TOT | STR | PRIM | LIT;
    case 'bool': return RO | TOT | BOOL | PRIM | LIT;
    case 'null': case 'undef': return RO | TOT | PRIM | LIT | NUL;
    case 'var': case 'this': return RO | TOT;
    case 'un': { const o = scal(0), a = f(1);
      if (o === 'not') return BOOL | PRIM | carry(a);
      if (o === 'typeof') return STR | PRIM | carry(a);
      if (o === 'void') return PRIM | NUL | carry(a);
      if (o === 'neg' && (a & NUM)) return NUM | PRIM | ((a & PRIM) ? carry(a) : 0);
      return 0; }
    case 'bin': { const o = scal(0), a = f(1), b = f(2); const both = (a & PRIM) && (b & PRIM) ? carry(a & b) : 0;
      if (o === 'seq' || o === 'sne') return BOOL | PRIM | carry(a & b);
      if (o === 'leq' || o === 'lne') return BOOL | PRIM | ((a & NUL) ? carry(b) : (b & NUL) ? carry(a) : both);
      if (['lt', 'le', 'gt', 'ge', 'in', 'instanceof'].includes(o)) return BOOL | PRIM | (o === 'in' || o === 'instanceof' ? 0 : both);
      if (o === 'add') { if ((a & NUM) && (b & NUM)) return NUM | PRIM | both; if (((a & STR) || (b & STR)) && (a & PRIM) && (b & PRIM)) return STR | PRIM | both; return both; }
      if (['sub', 'mul', 'div', 'mod', 'pow', 'band', 'bor', 'bxor', 'shl', 'shr', 'ushr'].includes(o)) {
        if ((a & NUM) || (b & NUM)) { r = NUM | PRIM | both; if (['band', 'bor', 'bxor', 'shl', 'shr', 'ushr'].includes(o)) r |= INT; return r; }
        return both; }
      return 0; }
    case 'and': case 'or': case 'nullish': { const a = f(0), b = f(1); return carry(a & b) | ((a & b) & (BOOL | PRIM)); }
    case 'cond': { const a = f(0), b = f(1), c = f(2); return carry(a & b & c) | ((b & c) & (BOOL | PRIM)); }
    case 'get': return (f(0) & RO) && (f(1) & RO) ? RO : 0;
    case 'arr': return carry(f(0));
    case 'mcall': { const nm = scal(1); const recv = eg.nodes[eg.find(n.ch[0])].find(x => x.op === 'T:arr');
      if (nm === 'includes' && recv && (F[eg.find(n.ch[2])] & RO)) return RO | BOOL | PRIM | carry(F[eg.find(n.ch[2])] & F[eg.find(recv.ch[0])]);
      return 0; }
    default: return 0;
  }
}
// ---- helpers on classes
const litTruth = (eg, c) => {
  for (const n of eg.nodes[eg.find(c)]) {
    if (n.op === 'T:bool') return { t: !!eg.sc(n.ch[0]).v };
    if (n.op === 'T:num') { const v = decNum(eg.sc(n.ch[0]).v); return { t: !(v === 0 || Number.isNaN(v)) }; }
    if (n.op === 'T:str') return { t: eg.sc(n.ch[0]).v.length > 0 };
    if (n.op === 'T:null' || n.op === 'T:undef') return { t: false };
  }
  return undefined;
};
const numLit = (eg, c) => { for (const n of eg.nodes[eg.find(c)]) if (n.op === 'T:num') return { v: decNum(eg.sc(n.ch[0]).v) }; return undefined; };
const strLit = (eg, c) => { for (const n of eg.nodes[eg.find(c)]) if (n.op === 'T:str') return { v: eg.sc(n.ch[0]).v }; return undefined; };
const isDecl = (eg, c) => eg.nodes[eg.find(c)].some(n => ['T:let', 'T:const', 'T:fndecl', 'T:multi', 'T:import', 'T:export'].includes(n.op) || (n.op === 'T:var' && !eg.sc(n.ch[0])));
const FOLD = { add: (a, b) => a + b, sub: (a, b) => a - b, mul: (a, b) => a * b, div: (a, b) => a / b, mod: (a, b) => a % b, pow: (a, b) => a ** b, band: (a, b) => a & b, bor: (a, b) => a | b, bxor: (a, b) => a ^ b, shl: (a, b) => a << b, shr: (a, b) => a >> b, ushr: (a, b) => a >>> b, lt: (a, b) => a < b, le: (a, b) => a <= b, gt: (a, b) => a > b, ge: (a, b) => a >= b, seq: (a, b) => a === b, sne: (a, b) => a !== b };
const COMPOUND = new Set(['add', 'sub', 'mul', 'div', 'mod', 'pow', 'band', 'bor', 'bxor', 'shl', 'shr', 'ushr']);
const OPSYM = { add: '+=', sub: '-=', mul: '*=', div: '/=', mod: '%=', pow: '**=', band: '&=', bor: '|=', bxor: '^=', shl: '<<=', shr: '>>=', ushr: '>>>=' };
const C = (c) => ({ c });
const nodeOf = (eg, c, tag) => eg.nodes[eg.find(c)].find(n => n.op === 'T:' + tag);
const sameC = (eg, a, b) => eg.find(a) === eg.find(b);
const isLitPrim = (eg, c, F) => (F[eg.find(c)] & LIT) && eg.nodes[eg.find(c)].some(n => ['T:num', 'T:str', 'T:bool', 'T:null', 'T:undef'].includes(n.op));
const seqLit = (eg, c, F, opname) => { for (const n of eg.nodes[eg.find(c)]) if (n.op === 'T:bin' && eg.sc(n.ch[0])?.v === opname && isLitPrim(eg, n.ch[2], F) && (F[eg.find(n.ch[1])] & RO)) return { x: n.ch[1], lit: n.ch[2] }; return null; };
const inclCall = (eg, c) => { for (const n of eg.nodes[eg.find(c)]) if (n.op === 'T:mcall' && eg.sc(n.ch[1])?.v === 'includes') { const ra = nodeOf(eg, n.ch[0], 'arr'); const args = eg.list(n.ch[2]); if (ra && args && args.length === 1) { const items = eg.list(ra.ch[0]); if (items) return { items, x: args[0] }; } } return null; };
const mkIncl = (items, x) => ['mcall', ['arr', items.map(C)], 'includes', [C(x)], false, null];
const hasNode = (eg, c, op) => eg.nodes[eg.find(c)].some(m => m.op === op);
// ---- the rules. each returns an array of specs equal to the class of node n
export const RULES = [
  { id: 'not-eq', why: 'exact: !(a===b) is a!==b (and ==,!= likewise), for every value', f(eg, c, n) {
    if (n.op !== 'T:un' || eg.sc(n.ch[0])?.v !== 'not') return [];
    const out = []; for (const m of eg.nodes[eg.find(n.ch[1])]) if (m.op === 'T:bin') { const o = eg.sc(m.ch[0])?.v; const dual = { seq: 'sne', sne: 'seq', leq: 'lne', lne: 'leq' }[o]; if (dual) out.push(['bin', dual, C(m.ch[1]), C(m.ch[2])]); } return out; } },
  { id: 'not-not-bool', why: 'exact when the inner value is already true/false (BOOL fact)', f(eg, c, n, F) {
    if (n.op !== 'T:un' || eg.sc(n.ch[0])?.v !== 'not') return [];
    const out = []; for (const m of eg.nodes[eg.find(n.ch[1])]) if (m.op === 'T:un' && eg.sc(m.ch[0])?.v === 'not' && (F[eg.find(m.ch[1])] & BOOL)) out.push(C(m.ch[1])); return out; } },
  { id: 'de-morgan', why: 'exact: !(a&&b) is !a||!b and !(a||b) is !a&&!b (all results are true/false, short-circuit order kept)', f(eg, c, n) {
    if (n.op !== 'T:un' || eg.sc(n.ch[0])?.v !== 'not') return [];
    const out = []; for (const m of eg.nodes[eg.find(n.ch[1])]) { if (m.op === 'T:and') out.push(['or', ['un', 'not', C(m.ch[0])], ['un', 'not', C(m.ch[1])]]); if (m.op === 'T:or') out.push(['and', ['un', 'not', C(m.ch[0])], ['un', 'not', C(m.ch[1])]]); } return out; } },
  { id: 'const-fold', why: 'exact: the literal result is computed with the real JS operator on the literal values', f(eg, c, n) {
    const out = [];
    if (n.op === 'T:bin') { const o = eg.sc(n.ch[0])?.v; const a = numLit(eg, n.ch[1]), b = numLit(eg, n.ch[2]);
      if (a && b && FOLD[o]) { const r = FOLD[o](a.v, b.v); out.push(typeof r === 'boolean' ? ['bool', r] : ['num', encNum(r)]); }
      const sa = strLit(eg, n.ch[1]), sb = strLit(eg, n.ch[2]);
      if (sa && sb && o === 'add') out.push(['str', sa.v + sb.v]);
      if (sa && sb && (o === 'seq' || o === 'sne')) out.push(['bool', o === 'seq' ? sa.v === sb.v : sa.v !== sb.v]); }
    if (n.op === 'T:un') { const o = eg.sc(n.ch[0])?.v; const a = numLit(eg, n.ch[1]); const t = litTruth(eg, n.ch[1]);
      if (o === 'not' && t) out.push(['bool', !t.t]);
      if (o === 'neg' && a) out.push(['num', encNum(-a.v)]); }
    return out; } },
  { id: 'literal-short-circuit', why: 'exact: a literal left side decides and/or/??/?: without evaluating the right side', f(eg, c, n) {
    const out = [];
    if (n.op === 'T:and' || n.op === 'T:or') { const t = litTruth(eg, n.ch[0]); if (t) { const a = n.op === 'T:and'; out.push(t.t === a ? C(n.ch[1]) : C(n.ch[0])); } }
    if (n.op === 'T:cond') { const t = litTruth(eg, n.ch[0]); if (t) out.push(C(t.t ? n.ch[1] : n.ch[2])); }
    if (n.op === 'T:nullish') { if (hasNode(eg, n.ch[0], 'T:null') || hasNode(eg, n.ch[0], 'T:undef')) out.push(C(n.ch[1])); else if (litTruth(eg, n.ch[0])) out.push(C(n.ch[0])); }
    return out; } },
  { id: 'cond-simplify', why: 'exact: c?false:true is !c; c?true:false is !!c; c?c:b is c||b and c?a:c is c&&a when c repeats without effect (RO); c?a:a is a when c cannot throw (TOT)', f(eg, c, n, F) {
    if (n.op !== 'T:cond') return []; const out = [];
    const isB = (x, v) => eg.nodes[eg.find(x)].some(m => m.op === 'T:bool' && eg.sc(m.ch[0])?.v === v);
    if (isB(n.ch[1], false) && isB(n.ch[2], true)) out.push(['un', 'not', C(n.ch[0])]);
    if (isB(n.ch[1], true) && isB(n.ch[2], false)) out.push(['un', 'not', ['un', 'not', C(n.ch[0])]]);
    if ((F[eg.find(n.ch[0])] & RO) && sameC(eg, n.ch[0], n.ch[1])) out.push(['or', C(n.ch[0]), C(n.ch[2])]);
    if ((F[eg.find(n.ch[0])] & RO) && sameC(eg, n.ch[0], n.ch[2])) out.push(['and', C(n.ch[0]), C(n.ch[1])]);
    if ((F[eg.find(n.ch[0])] & TOT) && sameC(eg, n.ch[1], n.ch[2])) out.push(C(n.ch[1]));
    return out; } },
  { id: 'and-or-same', why: 'exact: a&&a and a||a are a when evaluating a twice gives the same (RO)', f(eg, c, n, F) {
    if ((n.op === 'T:and' || n.op === 'T:or') && sameC(eg, n.ch[0], n.ch[1]) && (F[eg.find(n.ch[0])] & RO)) return [C(n.ch[0])]; return []; } },
  { id: 'algebra-ieee', why: 'exact for IEEE doubles: x*1, x/1, x-0 are x when x is a number (NUM fact; -0 and NaN keep); x+0, x|0, x>>0, x^0 are x only when x is an int32 value (INT fact: never -0); -(-x) is x when x is a number', f(eg, c, n, F) {
    const out = [];
    if (n.op === 'T:bin') { const o = eg.sc(n.ch[0])?.v; const a = n.ch[1], b = n.ch[2]; const nb = numLit(eg, b); const na = numLit(eg, a);
      if (nb && nb.v === 1 && (o === 'mul' || o === 'div') && (F[eg.find(a)] & NUM)) out.push(C(a));
      if (na && na.v === 1 && o === 'mul' && (F[eg.find(b)] & NUM)) out.push(C(b));
      if (nb && nb.v === 0 && !Object.is(nb.v, -0) && o === 'sub' && (F[eg.find(a)] & NUM)) out.push(C(a));
      if (nb && nb.v === 0 && !Object.is(nb.v, -0) && (o === 'add' || o === 'bor' || o === 'shr' || o === 'bxor') && (F[eg.find(a)] & INT)) out.push(C(a)); }
    if (n.op === 'T:un' && eg.sc(n.ch[0])?.v === 'neg') for (const m of eg.nodes[eg.find(n.ch[1])]) if (m.op === 'T:un' && eg.sc(m.ch[0])?.v === 'neg' && (F[eg.find(m.ch[1])] & NUM)) out.push(C(m.ch[1]));
    return out; } },
  { id: 'nullish-test', why: 'exact: x===undefined||x===null is x==null (and the && of !== is x!=null); x evaluated at most once either way (RO)', f(eg, c, n, F) {
    if (n.op !== 'T:or' && n.op !== 'T:and') return []; const isOr = n.op === 'T:or'; const o = isOr ? 'seq' : 'sne'; const out = [];
    const a = seqLit(eg, n.ch[0], F, o), b = seqLit(eg, n.ch[1], F, o);
    if (a && b && sameC(eg, a.x, b.x)) { const ia = hasNode(eg, a.lit, 'T:undef'), ib = hasNode(eg, b.lit, 'T:undef'), na = hasNode(eg, a.lit, 'T:null'), nb = hasNode(eg, b.lit, 'T:null'); if ((ia && nb) || (na && ib)) out.push(['bin', isOr ? 'leq' : 'lne', C(a.x), ['null']]); }
    return out; } },
  { id: 'membership', why: 'exact: x===L1||x===L2... is [L1,L2,..].includes(x) when every Li is a primitive literal other than NaN (includes uses SameValueZero = === without NaN) and x is RO (evaluated once instead of up to n times); dual for && of !==', f(eg, c, n, F) {
    if (n.op !== 'T:or' && n.op !== 'T:and') return []; const isOr = n.op === 'T:or'; const o = isOr ? 'seq' : 'sne'; const out = [];
    const wrap = (s) => isOr ? s : ['un', 'not', s];
    const a = seqLit(eg, n.ch[0], F, o), b = seqLit(eg, n.ch[1], F, o);
    if (a && b && sameC(eg, a.x, b.x)) out.push(wrap(mkIncl([a.lit, b.lit], a.x)));
    const asIncl = (cc) => { if (isOr) return inclCall(eg, cc); for (const m of eg.nodes[eg.find(cc)]) if (m.op === 'T:un' && eg.sc(m.ch[0])?.v === 'not') { const r = inclCall(eg, m.ch[1]); if (r) return r; } return null; };
    const ia = asIncl(n.ch[0]), ib = asIncl(n.ch[1]);
    if (ia && b && sameC(eg, ia.x, b.x) && (F[eg.find(ia.x)] & RO)) out.push(wrap(mkIncl([...ia.items, b.lit], ia.x)));
    if (ib && a && sameC(eg, ib.x, a.x) && (F[eg.find(ib.x)] & RO)) out.push(wrap(mkIncl([a.lit, ...ib.items], ib.x)));
    return out; } },
  { id: 'block-unwrap', why: 'exact: a block holding one statement that declares nothing is that statement', f(eg, c, n) {
    if (n.op !== 'T:block') return []; const l = eg.list(n.ch[0]); if (!l || l.length !== 1 || isDecl(eg, l[0])) return []; return [C(l[0])]; } },
  { id: 'if-return-to-cond', why: 'exact: if(c) return a; else return b  is  return c?a:b (c first, then one of a, b)', f(eg, c, n) {
    if (n.op !== 'T:if') return []; if (eg.sc(n.ch[2])) return [];
    const out = []; for (const r1 of eg.of(n.ch[1], 'return')) for (const r2 of eg.of(n.ch[2], 'return')) { if (eg.sc(r1.ch[0]) || eg.sc(r2.ch[0])) continue; out.push(['return', ['cond', C(n.ch[0]), C(r1.ch[0]), C(r2.ch[0])]]); } return out; } },
  { id: 'if-assign-to-cond', why: 'exact: if(c) x=a; else x=b  is  x = c?a:b  (x a plain variable; same evaluation order)', f(eg, c, n) {
    if (n.op !== 'T:if') return []; if (eg.sc(n.ch[2])) return [];
    const out = []; for (const e1 of eg.of(n.ch[1], 'expr')) for (const e2 of eg.of(n.ch[2], 'expr')) for (const a1 of eg.of(e1.ch[0], 'assign')) for (const a2 of eg.of(e2.ch[0], 'assign')) {
      if (eg.sc(a1.ch[0])?.v !== '=' || eg.sc(a2.ch[0])?.v !== '=' || !sameC(eg, a1.ch[1], a2.ch[1]) || !eg.of(a1.ch[1], 'var').length) continue;
      out.push(['expr', ['assign', '=', C(a1.ch[1]), ['cond', C(n.ch[0]), C(a1.ch[2]), C(a2.ch[2])]]]); } return out; } },
  { id: 'compound-assign', why: 'exact: x = x op y  is  x op= y  for a plain variable x (x read first, then y, then op: same order)', f(eg, c, n) {
    if (n.op !== 'T:assign' || eg.sc(n.ch[0])?.v !== '=' || !eg.of(n.ch[1], 'var').length) return [];
    const out = []; for (const b of eg.of(n.ch[2], 'bin')) { const o = eg.sc(b.ch[0])?.v; if (COMPOUND.has(o) && sameC(eg, b.ch[1], n.ch[1])) out.push(['assign', OPSYM[o], C(n.ch[1]), C(b.ch[2])]); } return out; } },
];
export const cost = (eg, n) => {
  const o = n.op; if (!o.startsWith('T:')) return 0;
  switch (o) { case 'T:assign': case 'T:update': return 2; case 'T:while': case 'T:for': case 'T:dowhile': case 'T:forof': case 'T:forin': return 3; case 'T:let': return 1.5; case 'T:var': return eg.sc(n.ch[0]) ? 1 : 1.5; default: return 1; }
};
// run saturation on one term. returns {term, fired:{rule:count}, iters, enodes}
export function restructure(term, opts = {}) {
  const eg = new EG(); const root = eg.add(term); const fired = {};
  const maxIt = opts.iters || 6, maxN = opts.maxNodes || 40000;
  let it = 0;
  for (; it < maxIt; it++) {
    eg.rebuild(); eg.analyse(analysis);
    const F = eg.flags; const adds = [];
    for (const c of eg.classes()) for (const n of eg.nodes[c]) for (const r of RULES) { const out = r.f(eg, c, n, F); for (const s of out) adds.push([r.id, c, s]); }
    let grew = false;
    for (const [id, c, s] of adds) { const k = eg.add(s); if (eg.find(k) !== eg.find(c)) { eg.union(k, c); fired[id] = (fired[id] || 0) + 1; grew = true; } }
    if (!grew || eg.size() > maxN) { it++; break; }
  }
  eg.rebuild();
  const { term: out, cost: cst } = eg.extract(root, cost);
  return { term: out, fired, iters: it, enodes: eg.size(), cost: cst };
}
