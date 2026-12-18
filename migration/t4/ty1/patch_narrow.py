def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        assert s.count(old) >= 1, (p, old[:70])
        s = s.replace(old, new, 1)
    open(p, 'w', encoding='utf8').write(s)

edit('tprint.mjs', [
# helpers placed before walkGuard
("  const leaves = (s) =>", """  // T4: narrowing in if/else and in ?: on an optional local:  v === undefined ? A : B   ->   match v { None => A, Some(v) => B }
  function optTest(c, env) {
    if (!(c[0] === 'bin' && ['seq', 'sne', 'leq', 'lne'].includes(c[1]))) return null;
    let x = c[2], l = c[3]; if (l[0] !== 'undef' && !(l[0] === 'var' && l[1] === 'undefined')) { [x, l] = [l, x]; } if (!(l[0] === 'undef' || (l[0] === 'var' && l[1] === 'undefined' && !env.vars.has('undefined')))) return null;
    if (x[0] !== 'var') return null; const v = env.vars.get(x[1]); if (!v || v.fc) return null; const t = find(v.t); if (t instanceof TV || typeof t === 'string' || t.k !== 'opt') return null; if (find(t.e) instanceof TV) return null;
    return { v, name: x[1], t, noneFirst: c[1] === 'seq' || c[1] === 'leq' };
  }
  function withNarrowed(env, g, fn) { const old = g.v; const nv = newVar(env, g.name, g.t.e, {}); nv.id = old.id; old.used = true; let out; try { out = fn(nv); } finally { env.vars.set(g.name, old); } return { nv, out }; }
  const leaves = (s) =>"""),
# if statement
("      case 'if': {\n        const fold = foldCond(s[1], env);", """      case 'if': {
        { const g = optTest(s[1], env); if (g && (s[3] || !g.noneFirst)) {
          const ns = g.noneFirst ? s[2] : (s[3] || ['empty']), ss = g.noneFirst ? (s[3] || ['empty']) : s[2];
          const nb = walkS(ns, env); const { nv, out: sb } = withNarrowed(env, g, () => walkS(ss, env));
          const subj = () => isCopy(g.t) ? g.v.id : `${g.v.id}.clone()`;
          return () => [`match ${subj()} {`, 'None => {', ...nb(), '}', `Some(${nv.used ? nv.id : '_'}) => {`, ...sb(), '}', '}'];
        } }
        const fold = foldCond(s[1], env);"""),
# ternary
("      case 'cond': {\n        const f = foldCond(e[1], env);\n        if (f !== null) return walkE(f ? e[2] : e[3], env);", """      case 'cond': {
        const f = foldCond(e[1], env);
        if (f !== null) return walkE(f ? e[2] : e[3], env);
        { const g = optTest(e[1], env); if (g) {
          const nonE = g.noneFirst ? e[2] : e[3], someE = g.noneFirst ? e[3] : e[2];
          const nb = walkE(nonE, env); const { nv, out: sb } = withNarrowed(env, g, () => walkE(someE, env)); unify(nb.t, sb.t);
          const subj = () => isCopy(g.t) ? g.v.id : `${g.v.id}.clone()`;
          return { t: nb.t, c: () => `match ${subj()} { None => ${nb.c()}, Some(${nv.used ? nv.id : '_'}) => ${sb.c()} }` };
        } }
        { const litN = (x) => x[0] === 'null' ? 'null' : (x[0] === 'undef' || (x[0] === 'var' && x[1] === 'undefined' && !env.vars.has('undefined'))) ? 'undef' : null; const la = litN(e[2]), lb = litN(e[3]);
          if ((la || lb) && !(la && lb)) { const c0 = cond(walkE(e[1], env)); const other = la ? walkE(e[3], env) : walkE(e[2], env); const L = la || lb; const to = find(other.t); if (!(to instanceof TV) && (to.k === 'opt' || to.k === 'nul')) NO('nested optional result of ?:'); const rt2 = L === 'null' ? nul(other.t) : opt(other.t);
            return { t: rt2, c: () => `if ${c0()} { ${la ? 'None' : `Some(${other.c()})`} } else { ${la ? `Some(${other.c()})` : 'None'} }` }; } }"""),
])
print('ok')
