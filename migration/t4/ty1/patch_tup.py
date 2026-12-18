def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        assert s.count(old) >= 1, (p, old[:70])
        s = s.replace(old, new, 1)
    open(p, 'w', encoding='utf8').write(s)

edit('tprint.mjs', [
("uni = (alts) => ({ k: 'uni', alts }),", "uni = (alts) => ({ k: 'uni', alts }), tup = (es) => ({ k: 'tup', es }),"),
("function occurs(v, t) { t = find(t); if (t === v) return true; if (typeof t === 'string') return false; if (t.e)", "function occurs(v, t) { t = find(t); if (t === v) return true; if (typeof t === 'string') return false; if (t.es) return t.es.some(x => occurs(v, x)); if (t.e)"),
("function resolved(t) { t = find(t); if (t instanceof TV) return false; if (typeof t === 'string') return true; if (t.k === 'uni') return true;", "function resolved(t) { t = find(t); if (t instanceof TV) return false; if (typeof t === 'string') return true; if (t.k === 'uni') return true; if (t.k === 'tup') return t.es.every(resolved);"),
("  if (a.k === 'uni') { if (a.alts", "  if (a.k === 'tup') { if (a.es.length !== b.es.length) NO('type clash ' + tstr(a) + ' vs ' + tstr(b)); a.es.forEach((x, i) => unify(x, b.es[i])); return; }\n  if (a.k === 'uni') { if (a.alts"),
("if (t.k === 'uni') return 'Uni<'", "if (t.k === 'tup') return 'Tup<' + t.es.map(tstr).join(',') + '>'; if (t.k === 'uni') return 'Uni<'"),
("const isCopy = (t) => { t = find(t); return t === 'num'", "const isCopy = (t) => { t = find(t); if (t.k === 'tup') return t.es.every(isCopy); return t === 'num'"),
("  if (term.vec) { const e = fromTerm(term.vec); return e && vec(e); }", "  if (term.tup) { const es = term.tup.map(fromTerm); return es.every(x => x) ? tup(es) : null; }\n  if (term.vec) { const e = fromTerm(term.vec); return e && vec(e); }"),
("function rty(t) { t = res(t); if (t.k === 'uni')", "function rty(t) { t = res(t); if (t.k === 'tup') return '(' + t.es.map(rty).join(', ') + (t.es.length === 1 ? ',' : '') + ')'; if (t.k === 'uni')"),
("      if (t.k === 'vec' || t.k === 'rec') return `{ let _ = ${c}; true }`;", "      if (t.k === 'vec' || t.k === 'rec' || t.k === 'tup') return `{ let _ = ${c}; true }`;"),
("if (T.k === 'vec' || T.k === 'rec') NO('identity comparison of objects');", "if (T.k === 'vec' || T.k === 'rec' || T.k === 'tup') NO('identity comparison of objects');"),
# array literal -> tuple
("        const et = new TV(); const items = e[1].map(x => { if (x[0] === 'spread' || x[0] === 'hole') NO('array spread/hole'); const r = walkE(x, env); unify(et, r.t); return r; });\n        return { t: vec(et), c: () => `vec![${items.map(i => i.c()).join(', ')}]` };",
 "        const raw = e[1].map(x => { if (x[0] === 'spread' || x[0] === 'hole') NO('array spread/hole'); return walkE(x, env); });\n        { const ts = raw.map(r => find(r.t)); if (raw.length >= 2 && ts.every(t => !(t instanceof TV) && (isPrim(t))) && new Set(ts).size > 1) return { t: tup(raw.map(r => r.t)), c: () => `(${raw.map(i => unp(i.c())).join(', ')})` }; }   // T4: [number, text] is a tuple\n        const et = new TV(); const items = raw.map(r => { unify(et, r.t); return r; });\n        return { t: vec(et), c: () => `vec![${items.map(i => i.c()).join(', ')}]` };"),
# literal index on a tuple; Option unwrap for index
("    const i = asNum(walkE(k, env)); const t = find(a.t);", "    if (k[0] === 'num' && Number.isInteger(k[1]) && k[1] >= 0) { const a2 = unwrapOpt(a, String(k[1]), env); const t2 = find(a2.t); if (!(t2 instanceof TV) && t2.k === 'tup') { const ix = k[1]; if (ix >= t2.es.length) NO('tuple index out of range'); return { t: t2.es[ix], c: () => { const base = a2.v ? a2.v.id : `(${a2.c()})`; return isCopy(t2.es[ix]) ? `${base}.${ix}` : `${base}.${ix}.clone()`; } }; } }\n    const i = asNum(walkE(k, env)); const t = find(a.t);"),
])

edit('run.mjs', [
("  if (t.k === 'uni') { if (typeof v === 'number'", "  if (t.k === 'tup') { if (!Array.isArray(v) || v.length !== t.es.length) return null; const xs = v.map((x, i) => enc(x, t.es[i])); return xs.includes(null) ? null : '[' + xs.join(',') + ']'; }\n  if (t.k === 'uni') { if (typeof v === 'number'"),
("  if (t.k === 'uni') { const a = R.pick(t.alts);", "  if (t.k === 'tup') return t.es.map(x => gen(x, R, pool, nil, depth + 1));\n  if (t.k === 'uni') { const a = R.pick(t.alts);"),
("    else if (t.k === 'uni') { const U = rt; body = `match j { J::O(o)", "    else if (t.k === 'tup') { const ds = t.es.map(dec); body = `match j { J::A(a) => (${ds.map((d, i) => `${d}(&a[${i}])`).join(', ')}${t.es.length === 1 ? ',' : ''}), _ => panic!(\"tup\") }`; }\n    else if (t.k === 'uni') { const U = rt; body = `match j { J::O(o)"),
("    else if (t.k === 'uni') { const U = rt; body = `match x { ", "    else if (t.k === 'tup') { const es = t.es.map(en); body = `format!(\"[{}]\", [${es.map((e, i) => `${e}(&x.${i})`).join(', ')}].join(\",\"))`; }\n    else if (t.k === 'uni') { const U = rt; body = `match x { "),
("function rtyStr(t) { t = find(t);", "function rtyStr(t) { t = find(t); if (t.k === 'tup') return '(' + t.es.map(rtyStr).join(', ') + ')';"),
])

edit('../gate/judge.mjs', [
("    const id = ident(); if (id === 'Uni')", "    const id = ident(); if (id === 'Tup') { i++; const es = [ty()]; while (s[i] === ',') { i++; es.push(ty()); } i++; return { tup: es }; }\n    if (id === 'Uni')"),
("  if (t.uni) { if (typeof v === 'number'", "  if (t.tup) { if (!Array.isArray(v) || v.length !== t.tup.length) return null; const xs = v.map((x, i) => tyEnc(x, t.tup[i])); return xs.includes(null) ? null : '[' + xs.join(',') + ']'; }\n  if (t.uni) { if (typeof v === 'number'"),
("  if (t.uni) { const k = Object.keys(j)[0];", "  if (t.tup) return j.map((x, i) => tyDec(x, t.tup[i]));\n  if (t.uni) { const k = Object.keys(j)[0];"),
])
print('patched tup')
