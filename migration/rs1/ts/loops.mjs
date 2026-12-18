// RS1 loop recognition: for-of loops over an array that is dense BY CONSTRUCTION become map / filter / some / every / fold (reduce).
// Side facts (all checked syntactically): XS is Object.keys/values/entries(..), an array literal without holes/spreads, or a const bound to one of those and never assigned;
// the loop body leaves the function by no return/break/continue (except the some/every shape), does not mention XS, `this`, `arguments`;
// the accumulator is declared right before the loop and read nowhere else in between.
import { size, countVar, countAssign, pureSyn } from './stmts.mjs';
import { boundNames } from './modpass.mjs';
export const lloops = {};
const bump = (k) => { lloops[k] = (lloops[k] || 0) + 1; };
const hasTagAny = (t, tags) => { let f = false; const w = (x) => { if (f) return; if (Array.isArray(x)) { if (typeof x[0] === 'string' && tags.has(x[0])) { f = true; return; } for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) w(x.body); }; w(t); return f; };
const BAD = new Set(['return', 'break', 'continue', 'this', 'args', 'label', 'try', 'delete']);
const COMP = { '+=': 'add', '-=': 'sub', '*=': 'mul', '/=': 'div', '%=': 'mod', '**=': 'pow', '&=': 'band', '|=': 'bor', '^=': 'bxor', '<<=': 'shl', '>>=': 'shr', '>>>=': 'ushr' };
const denseExpr = (e) => e && ((e[0] === 'mcall' && e[1][0] === 'var' && e[1][1] === 'Object' && ['keys', 'values', 'entries'].includes(e[2])) || (e[0] === 'arr' && e[1].every(x => x[0] !== 'spread' && x[0] !== 'hole')));
function denseXS(xs, fn) {
  if (denseExpr(xs)) return 'by-construction';
  if (xs[0] === 'var') { // const bound once to a dense expression
    let found = null; const w = (x) => { if (Array.isArray(x)) { if (x[0] === 'const' && x[1][0] === 'pvar' && x[1][1] === xs[1] && x[2]) found = found === null ? x[2] : false; for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) w(x.body); }; w(fn);
    if (found && denseExpr(found) && countAssign(fn, xs[1]) === 0) return 'const-local';
  }
  return null;
}
const exprStmt = (s) => s && s[0] === 'expr' ? s[1] : null;
const single = (s) => { while (s && s[0] === 'block' && s[1].length === 1) s = s[1][0]; return s; };
const mkFn = (params, body) => ['fn', { name: null, params: params.map(p => ({ pat: p, def: null, rest: false })), body, arrow: true, exprBody: false, strict: false, selfBind: false }];
const mkFnE = (params, e) => ['fn', { name: null, params: params.map(p => ({ pat: p, def: null, rest: false })), body: e, arrow: true, exprBody: true, strict: false, selfBind: false }];
const isPushOf = (e, out) => e && e[0] === 'mcall' && e[1][0] === 'var' && e[1][1] === out && e[2] === 'push' && e[3].length === 1 && e[3][0][0] !== 'spread' && !e[4];
// try to rewrite list L at position i. returns true if changed
export function loopPass(L, fn) {
  let changed = false;
  for (let i = 0; i < L.length; i++) {
    const lp = L[i]; if (lp[0] !== 'forof') continue;
    const [, kind, pat, xs, body] = lp; if (kind !== 'const' && kind !== 'let') continue;
    const prov = denseXS(xs, fn); if (!prov) continue;
    if (hasTagAny(body, BAD)) { // some/every shape: for (x of XS) if (C) return B;   followed by   return !B
      const nxt = L[i + 1]; const s = single(body);
      if (s && s[0] === 'if' && !s[3] && nxt && nxt[0] === 'return' && nxt[1] && nxt[1][0] === 'bool') {
        const r = single(s[2]); if (r && r[0] === 'return' && r[1] && r[1][0] === 'bool' && r[1][1] !== nxt[1][1] && !hasTagAny(s[1], BAD) && countVar(s[1], '') === 0 && !countVar(s[1], xs[0] === 'var' ? xs[1] : '\u0000')) {
          const cb = mkFnE([pat], r[1][1] ? s[1] : ['un', 'not', s[1]]);
          // hit-returns-true: some(C) ; hit-returns-false (and fall through true): every(!C)
          L.splice(i, 2, ['return', ['mcall', xs, r[1][1] ? 'some' : 'every', [cb], false, null]]); bump(r[1][1] ? 'for-of -> some' : 'for-of -> every'); changed = true; i--; continue; }
      }
      continue;
    }
    if (xs[0] === 'var' && countVar(body, xs[1]) > 0) continue;
    const dcl = L[i - 1]; if (!dcl || (dcl[0] !== 'const' && dcl[0] !== 'let') || dcl[1][0] !== 'pvar' || !dcl[2]) continue;
    const acc = dcl[1][1]; const init = dcl[2];
    if (countVar(init, acc) > 0) continue;
    const initOk = pureSyn(init) || ((init[0] === 'arr' || init[0] === 'obj') && init[1].length === 0);
    const bl = body[0] === 'block' ? body[1] : [body]; if (!bl.length) continue;
    const last = bl[bl.length - 1]; const pre = bl.slice(0, -1);
    // prefix statements may only declare locals or guard with a throw; they must not assign outside names
    const loc = boundNames(['block', bl]); let ok = true;
    for (const s of pre) { if (s[0] === 'const' || s[0] === 'let') continue; if (s[0] === 'if' && !s[3] && single(s[2])[0] === 'throw') continue; ok = false; }
    if (!ok) continue;
    for (const nm of new Set(['a'])) { /* placeholder to keep structure simple */ }
    const outer = (nm) => !loc.has(nm);
    // any assignment to a name that is not local to the body (other than the accumulator in the last statement) blocks the move
    let bad = false; const w = (x) => { if (bad) return; if (Array.isArray(x)) { if ((x[0] === 'assign' && x[2][0] === 'var') || (x[0] === 'update' && x[3][0] === 'var')) { const nm = x[0] === 'assign' ? x[2][1] : x[3][1]; if (outer(nm)) bad = true; } else if (x[0] === 'assign' || x[0] === 'update') { /* member writes: allowed only when the target root is local */ const tg = x[0] === 'assign' ? x[2] : x[3]; let r = tg; while (r && r[0] === 'get') r = r[1]; if (!(r && r[0] === 'var' && loc.has(r[1]))) bad = true; } for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) w(x.body); };
    for (const s of pre) w(s);
    if (bad) continue;
    const e = exprStmt(last);
    // fold: last statement acc op= E  /  acc = E
    if (e && e[0] === 'assign' && e[2][0] === 'var' && e[2][1] === acc) {
      if (countAssign(['block', [...pre]], acc) > 0) continue;
      if (countAssign(fn, acc) !== 1) continue;
      const rhs = e[1] === '=' ? e[3] : COMP[e[1]] ? ['bin', COMP[e[1]], ['var', acc], e[3]] : null; if (!rhs) continue;
      if (hasTagAny(rhs, new Set(['assign', 'update'])) || !initOk) continue;
      const cb = mkFn([['pvar', acc], pat], [...pre, ['return', rhs]]);
      const decl = [dcl[0] === 'let' && countAssign(fn, acc) > 1 ? 'let' : 'const', ['pvar', acc], ['mcall', xs, 'reduce', [cb, init], false, null]];
      L.splice(i - 1, 2, decl); bump('for-of -> fold (reduce)'); changed = true; i--; continue;
    }
    // map / filter: last statement  out.push(E)  or  if (C) out.push(E)
    if (pre.length === 0 && dcl[2][0] === 'arr' && dcl[2][1].length === 0) {
      const mk = (kindName, cbs) => { const decl = [countAssign(fn, acc) === 0 ? 'const' : dcl[0], ['pvar', acc], cbs]; L.splice(i - 1, 2, decl); bump(kindName); changed = true; i--; };
      if (e && isPushOf(e, acc) && !countVar(e[3][0], acc)) { mk('for-of -> map', ['mcall', xs, 'map', [mkFnE([pat], e[3][0])], false, null]); continue; }
      if (last[0] === 'if' && !last[3]) { const pe = exprStmt(single(last[2])); if (pe && isPushOf(pe, acc) && !countVar(pe[3][0], acc) && !countVar(last[1], acc) && !hasTagAny(last[1], new Set(['assign', 'update']))) {
        const item = pe[3][0]; const isId = pat[0] === 'pvar' && item[0] === 'var' && item[1] === pat[1];
        const flt = ['mcall', xs, 'filter', [mkFnE([pat], last[1])], false, null];
        mk(isId ? 'for-of -> filter' : 'for-of -> filter+map', isId ? flt : ['mcall', flt, 'map', [mkFnE([pat], item)], false, null]); continue; } }
    }
  }
  return changed;
}
