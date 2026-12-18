// RS1 statement-list moves (guarded, exact by the side conditions written next to each move).
// These work on statement LISTS (variable length), which the e-graph does not handle well; every move keeps the evaluation order.
export const size = (t) => { let n = 0; const w = (x) => { if (Array.isArray(x)) { if (typeof x[0] === 'string') n++; for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) { w(x.body); for (const p of x.params) { w(p.pat); w(p.def); } } }; w(t); return n; };
const J = JSON.stringify;
const isTermTag = (t) => Array.isArray(t) && typeof t[0] === 'string';
export const countVar = (t, name) => { let n = 0; const w = (x) => { if (Array.isArray(x)) { if (x[0] === 'var' && x[1] === name && x.length === 2) n++; for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object') { if (x.params) { w(x.body); for (const p of x.params) { w(p.pat); w(p.def); } } } }; w(t); return n; };
export const countAssign = (t, name) => { let n = 0; const pat = (p) => { if (!Array.isArray(p)) return; if (p[0] === 'pvar' && p[1] === name) n++; else for (const y of p) if (y && typeof y === 'object') pat(y); };
  const w = (x) => { if (Array.isArray(x)) { if (x[0] === 'assign') { const tg = x[2]; if (tg[0] === 'var' && tg[1] === name) n++; else if (tg[0] === 'pobj' || tg[0] === 'parr' || tg[0] === 'pvar') pat(tg); }
    if (x[0] === 'update' && x[3][0] === 'var' && x[3][1] === name) n++;
    if ((x[0] === 'forof' || x[0] === 'forin') && x[1] === 'assign') pat(x[2]);
    for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) { w(x.body); for (const p of x.params) { w(p.def); } } }; w(t); return n; };
const hasTag = (t, tags) => { let f = false; const w = (x) => { if (f) return; if (Array.isArray(x)) { if (typeof x[0] === 'string' && tags.has(x[0])) { f = true; return; } for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) { w(x.body); } }; w(t); return f; };
const hasVarDecl = (t) => { let f = false; const w = (x) => { if (f) return; if (Array.isArray(x)) { if (x[0] === 'fndecl' || x[0] === 'multi' || (x[0] === 'var' && Array.isArray(x[1]))) { f = true; return; } for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) w(x.body); }; w(t); return f; };
const EFFECT = new Set(['call', 'mcall', 'new', 'assign', 'update', 'delete', 'fn', 'require', 'tpl', 'spread', 'obj', 'arr', 'regex']);
export const pureSyn = (e) => !hasTag(e, EFFECT);
const LIT = new Set(['num', 'str', 'bool', 'null', 'undef']);
const terminates = (s) => { if (!s) return false; const g = s[0]; if (g === 'return' || g === 'throw' || g === 'break' || g === 'continue') return true; if (g === 'block') return s[1].length > 0 && terminates(s[1][s[1].length - 1]); if (g === 'if') return !!s[3] && terminates(s[2]) && terminates(s[3]); return false; };
const LEX = new Set(['let', 'const', 'fndecl', 'multi', 'import', 'export', 'export-default']);
const hasLexTop = (l) => l.some(s => LEX.has(s[0]));
const VARFN = new Set(['fndecl', 'multi']);
const asList = (s) => s[0] === 'block' ? s[1] : [s];
const single = (s) => { while (s && s[0] === 'block' && s[1].length === 1 && !LEX.has(s[1][0][0])) s = s[1][0]; return s; };
const truthyLit = (e) => { if (e[0] === 'bool') return e[1]; if (e[0] === 'num') return !(e[1] === 0 || e[1] === 'NaN' || e[1] === '-0'); if (e[0] === 'str') return e[1].length > 0; if (e[0] === 'null' || e[0] === 'undef') return false; return undefined; };
// returns null | {expr, leaves}
function chainExpr(s, x, dflt) {
  s = single(s); if (!s) return null;
  if (s[0] === 'expr' && s[1][0] === 'assign' && s[1][1] === '=' && s[1][2][0] === 'var' && s[1][2][1] === x) return { e: s[1][3], n: 1 };
  if (s[0] === 'if') { const t = chainExpr(s[2], x, dflt); if (!t) return null; let f; if (s[3]) { f = chainExpr(s[3], x, dflt); if (!f) return null; } else { if (dflt === null) return null; f = { e: dflt, n: 0 }; } return { e: ['cond', s[1], t.e, f.e], n: t.n + f.n }; }
  return null;
}
export const stats = {};
export const hooks = { loop: null };
const bump = (k) => { stats[k] = (stats[k] || 0) + 1; };
// one pass over a statement list; returns new list (or same)
function fixList(L, fn) {
  let out = L.slice(); let changed = true, guard = 0;
  while (changed && guard++ < 20) {
    changed = false;
    // (a) dead code after a terminator
    for (let i = 0; i < out.length - 1; i++) if (['return', 'throw', 'break', 'continue'].includes(out[i][0])) {
      const rest = out.slice(i + 1); if (rest.some(s => hasVarDecl(s))) break;
      out = out.slice(0, i + 1); bump('dead-after-terminator'); changed = true; break; }
    if (changed) continue;
    // (b) constant condition
    for (let i = 0; i < out.length; i++) { const s = out[i]; if (s[0] === 'if' && LIT.has(s[1][0])) { const t = truthyLit(s[1]); if (t === undefined) continue; const keep = t ? s[2] : s[3]; const drop = t ? s[3] : s[2]; if (drop && hasVarDecl(drop)) continue; if (keep && keep[0] === 'block' && !hasLexTop(keep[1])) out.splice(i, 1, ...keep[1]); else if (keep && keep[0] !== 'block') out.splice(i, 1, keep); else if (!keep) out.splice(i, 1); else continue; bump('dead-branch'); changed = true; break; } }
    if (changed) continue;
    // (c) else after a branch that always leaves: flatten (early-return flattening)
    for (let i = 0; i < out.length; i++) { const s = out[i]; if (s[0] === 'if' && s[3] && terminates(s[2])) { const e = s[3]; const el = asList(e); if (hasLexTop(el)) continue; out.splice(i, 1, ['if', s[1], s[2], null], ...el); bump('flatten-else-after-exit'); changed = true; break; } }
    if (changed) continue;
    // (d) if(c) return a;  return b   ->   return c ? a : b   (small values only)
    for (let i = 0; i < out.length - 1; i++) { const s = out[i], r = out[i + 1]; if (s[0] === 'if' && !s[3] && r[0] === 'return' && r[1]) { const t = single(s[2]); if (t && t[0] === 'return' && t[1] && size(t[1]) <= 10 && size(r[1]) <= 10 && !hasTag(t[1], new Set(['cond'])) && !hasTag(r[1], new Set(['cond']))) { out.splice(i, 2, ['return', ['cond', s[1], t[1], r[1]]]); bump('guard-return-to-cond'); changed = true; break; } } }
    if (changed) continue;
    // (e) mutable local that is only set by an if-chain becomes a const holding a conditional
    for (let i = 0; i < out.length; i++) { const d = out[i];
      if (d[0] !== 'let' || d[1][0] !== 'pvar') continue; const x = d[1][1]; const nxt = out[i + 1]; if (!nxt || nxt[0] !== 'if') continue;
      const A = d[2]; let ch;
      if (A === null) ch = chainExpr(nxt, x, null);
      else if (LIT.has(A[0]) || A[0] === 'var') ch = chainExpr(nxt, x, A); else continue;
      if (!ch || ch.n === 0) continue;
      if (countAssign(fn, x) !== ch.n) continue;
      if (countVar(nxt, x) !== ch.n) continue;   // x is only the assigned target inside the chain (counted as var by lifter)
      if (A && A[0] === 'var' && !pureSyn(nxt)) continue;
      out.splice(i, 2, ['const', ['pvar', x], ch.e]); bump('mutable-to-const'); changed = true; break; }
    if (changed) continue;
    if (hooks.loop && hooks.loop(out, fn)) { changed = true; continue; }
    // (f) unused declaration: const/let x = e with no reads and no writes of x in the whole function
    for (let i = 0; i < out.length; i++) { const d = out[i]; if ((d[0] === 'const' || d[0] === 'let') && d[1][0] === 'pvar' && d[2]) { const x = d[1][1]; if (countVar(fn, x) === 0 && countAssign(fn, x) === 0) { if (pureSyn(d[2]) || LIT.has(d[2][0]) || d[2][0] === 'var') out.splice(i, 1); else out.splice(i, 1, ['expr', d[2]]); bump('unused-declaration'); changed = true; break; } } }
  }
  return out;
}
// walk all functions/blocks bottom-up
export function listPass(t, fnCtx) {
  const walk = (x, ctx) => {
    if (Array.isArray(x)) {
      if (typeof x[0] === 'string') {
        const y = x.map((c, i) => i === 0 ? c : (c && typeof c === 'object' ? walk(c, ctx) : c));
        if (y[0] === 'block') y[1] = fixList(y[1], ctx);
        if (y[0] === 'try') { if (y[1]) y[1] = fixList(y[1], ctx); if (y[3]) y[3] = fixList(y[3], ctx); if (y[4]) y[4] = fixList(y[4], ctx); }
        return y;
      }
      return x.map(c => c && typeof c === 'object' ? walk(c, ctx) : c);
    }
    if (x && typeof x === 'object' && x.params) {
      const o = { ...x }; o.params = x.params.map(p => ({ ...p, pat: p.pat, def: p.def ? walk(p.def, ctx) : p.def }));
      if (Array.isArray(x.body) && !x.exprBody) { const ctx2 = x; const b = walk(x.body, ctx2); o.body = fixList(b, ctx2); } else o.body = walk(x.body, ctx);
      return o;
    }
    return x;
  };
  return walk(t, fnCtx);
}
