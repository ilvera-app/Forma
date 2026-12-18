import sys
def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        assert s.count(old) >= 1, (p, old[:70])
        s = s.replace(old, new, 1)
    open(p, 'w', encoding='utf8').write(s)

edit('tprint.mjs', [
("dict = (e) => ({ k: 'dict', e }),", "dict = (e) => ({ k: 'dict', e }), uni = (alts) => ({ k: 'uni', alts }),"),
("function resolved(t) { t = find(t); if (t instanceof TV) return false; if (typeof t === 'string') return true;", "function resolved(t) { t = find(t); if (t instanceof TV) return false; if (typeof t === 'string') return true; if (t.k === 'uni') return true;"),
("  if (a.k === 'vec' || a.k === 'opt' || a.k === 'nul' || a.k === 'dict' || a.k === 'dv') {", "  if (a.k === 'uni') { if (a.alts.join('|') !== b.alts.join('|')) NO('type clash ' + tstr(a) + ' vs ' + tstr(b)); return; }\n  if (a.k === 'vec' || a.k === 'opt' || a.k === 'nul' || a.k === 'dict' || a.k === 'dv') {"),
("if (t.k === 'dict') return 'Dict<' + tstr(t.e) + '>';", "if (t.k === 'uni') return 'Uni<' + t.alts.join('|') + '>'; if (t.k === 'dict') return 'Dict<' + tstr(t.e) + '>';"),
("function rty(t) { t = res(t);", "const uniName = (t) => 'U' + t.alts.map(a => a[0].toUpperCase() + a.slice(1)).join('');\n  const unisUsed = new Map();\n  function rty(t) { t = res(t); if (t.k === 'uni') { unisUsed.set(uniName(t), t.alts); return uniName(t); }"),
("  function dvWrap(vt, r, un = true)", """  // T4: unions of primitive values (number | text | boolean) as Rust enums; made where branches / returns of different primitive types meet
  const isPrim = (t) => t === 'num' || t === 'str' || t === 'bool';
  function joinUni(items) { const ts = items.map(x => find(x.t)); if (ts.some(t => t instanceof TV)) return null; const alts = new Set(); for (const t of ts) { if (isPrim(t)) alts.add(t); else if (t.k === 'uni') t.alts.forEach(x => alts.add(x)); else return null; } if (alts.size < 2) return null; return uni([...alts].sort()); }
  function wrapU(r, U) { const t = find(r.t); const c = unp(r.c()); if (t.k === 'uni') { if (t.alts.join('|') !== U.alts.join('|')) NO('union widening'); return c; } return `${uniName(U)}::${t[0].toUpperCase() + t.slice(1)}(${c})`; }
  function dvWrap(vt, r, un = true)"""),
("const c = cond(walkE(e[1], env)), a = walkE(e[2], env), b = walkE(e[3], env); unify(a.t, b.t); return { t: a.t, c: () => `if ${c()} { ${a.c()} } else { ${b.c()} }` };",
 "const c = cond(walkE(e[1], env)), a = walkE(e[2], env), b = walkE(e[3], env); { const ta = find(a.t), tb = find(b.t); if (!(ta instanceof TV) && !(tb instanceof TV) && ta !== tb && (isPrim(ta) || ta.k === 'uni') && (isPrim(tb) || tb.k === 'uni')) { const U = joinUni([a, b]); if (U) return { t: U, c: () => `if ${c()} { ${wrapU(a, U)} } else { ${wrapU(b, U)} }` }; } } unify(a.t, b.t); return { t: a.t, c: () => `if ${c()} { ${a.c()} } else { ${b.c()} }` };"),
("const r = walkE(s[1], env); info.rets.push({ kind: 'val', t: r.t }); return () => [wrapIt(unp(r.c()))];", "const r = walkE(s[1], env); info.rets.push({ kind: 'val', t: r.t, r }); return () => [wrapIt(info.retUni ? wrapU(r, info.retUni) : unp(r.c()))];"),
("    const T = new TV(); for (const v of vals) unify(T, v.t); const tt = find(T);", "    const T = new TV(); { const rts = vals.map(v => find(v.t)); if (vals.length > 1 && rts.every(t => !(t instanceof TV) && (isPrim(t) || t.k === 'uni')) && new Set(rts.map(t => tstr(t))).size > 1) { const U = joinUni(vals); if (U) { info.retUni = U; unify(T, U); } } }\n    if (!info.retUni) for (const v of vals) unify(T, v.t); const tt = find(T);"),
("      const decl = [...structs.values()].map(", "      const unDecl = [...unisUsed].map(([n, alts]) => `#[derive(Debug, Clone, PartialEq)]\\npub enum ${n} {\\n${alts.map(a => `    ${a[0].toUpperCase() + a.slice(1)}(${a === 'num' ? 'f64' : a === 'str' ? 'S' : 'bool'}),`).join('\\n')}\\n}`);\n      const decl = unDecl.concat([...structs.values()].map("),
("`#[derive(Debug, Clone, PartialEq, Default)]\\npub struct ${st.name} {\\n${st.fields.map(([n, t]) => `    pub ${fld(n)}: ${t},`).join('\\n')}\\n}`);", "`#[derive(Debug, Clone, PartialEq, Default)]\\npub struct ${st.name} {\\n${st.fields.map(([n, t]) => `    pub ${fld(n)}: ${t},`).join('\\n')}\\n}`));"),
])

edit('run.mjs', [
("  if (t.k === 'nul') { if (v === null) return 'null';", "  if (t.k === 'uni') { if (typeof v === 'number' && t.alts.includes('num')) return '{\"n\":\"' + hex(v) + '\"}'; if (typeof v === 'string' && t.alts.includes('str')) return '{\"s\":' + units(v) + '}'; if (typeof v === 'boolean' && t.alts.includes('bool')) return '{\"b\":' + v + '}'; return null; }\n  if (t.k === 'nul') { if (v === null) return 'null';"),
("  if (t.k === 'nul') return R.r() < 0.25", "  if (t.k === 'uni') { const a = R.pick(t.alts); return gen(a, R, pool, nil, depth + 1); }\n  if (t.k === 'nul') return R.r() < 0.25"),
("    else if (t.k === 'opt' || t.k === 'nul') { const d = dec(t.e);", "    else if (t.k === 'uni') { const U = rt; body = `match j { J::O(o) => match o[0].0.as_str() { ${t.alts.map(a => `\"${a[0]}\" => ${U}::${a[0].toUpperCase() + a.slice(1)}(${dec(a)}(&o[0].1))`).join(', ')}, _ => panic!(\"uni\") }, _ => panic!(\"uni\") }`; }\n    else if (t.k === 'opt' || t.k === 'nul') { const d = dec(t.e);"),
("    else if (t.k === 'opt' || t.k === 'nul') { const e = en(t.e);", "    else if (t.k === 'uni') { const U = rt; body = `match x { ${t.alts.map(a => `${U}::${a[0].toUpperCase() + a.slice(1)}(v) => format!(\"{{\\\\\"${a[0]}\\\\\":{}}}\", ${en(a)}(${a === 'bool' ? 'v' : '&v'}))`).join(', ')} }`; }\n    else if (t.k === 'opt' || t.k === 'nul') { const e = en(t.e);"),
("function rtyStr(t) { t = find(t);", "function rtyStr(t) { t = find(t); if (t.k === 'uni') return 'U' + t.alts.map(a => a[0].toUpperCase() + a.slice(1)).join('');"),
])

edit('../gate/judge.mjs', [
("    const id = ident(); if (id === 'Vec'", "    const id = ident(); if (id === 'Uni') { i++; const alts = [ident()]; while (s[i] === '|') { i++; alts.push(ident()); } i++; return { uni: alts }; }\n    if (id === 'Vec'"),
("  if (t.nul) return v === null", "  if (t.uni) { if (typeof v === 'number' && t.uni.includes('num')) return '{\"n\":\"' + hexf(v) + '\"}'; if (typeof v === 'string' && t.uni.includes('str')) return '{\"s\":' + unf(v) + '}'; if (typeof v === 'boolean' && t.uni.includes('bool')) return '{\"b\":' + v + '}'; return null; }\n  if (t.nul) return v === null"),
("  if (t.nul) return j === null ? null : tyDec(j, t.nul);", "  if (t.nul) return j === null ? null : tyDec(j, t.nul);\n  if (t.uni) { const k = Object.keys(j)[0]; return tyDec(j[k], k === 'n' ? 'num' : k === 's' ? 'str' : 'bool'); }"),
])
print('patched')
