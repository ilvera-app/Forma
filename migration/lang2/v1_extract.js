'use strict';
// V1 STEP 1: read a TypeScript file, find every function we could rewrite, lift it with the real lifter, report why not when it can't.
const ts = require('typescript'); const fs = require('fs'); const L = require('./liftlib.js');
const [,, file, outp] = process.argv;
const text = fs.readFileSync(file, 'utf8');
const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS);
const out = [];
const kindOf = t => t === 'number' ? 'number' : t === 'boolean' ? 'boolean' : null;
function handle(fn, stmt, name) {
  const rec = { name, start: stmt.getStart(sf), end: stmt.getEnd(), src: text.slice(stmt.getStart(sf), stmt.getEnd()), exported: !!(ts.getCombinedModifierFlags && (ts.getCombinedModifierFlags(stmt) & ts.ModifierFlags.Export)) };
  const sig = []; rec.pnames = [];
  for (const p of fn.parameters) { rec.pnames.push(p.name.getText(sf)); const k = p.type ? kindOf(p.type.getText(sf)) : null; if (!k) { rec.cant = 'parameter without number/boolean type: ' + p.getText(sf); } sig.push(k); }
  rec.sig = sig; rec.line = sf.getLineAndCharacterOfPosition(rec.start).line + 1;
  if (rec.cant) { out.push(rec); return; }
  const rets = fn.type ? [kindOf(fn.type.getText(sf))].filter(Boolean) : ['number', 'boolean'];
  if (!rets.length) { rec.cant = 'return type is not number/boolean'; out.push(rec); return; }
  let last = null;
  for (const ret of rets) {
    const r = L.liftSource(rec.src, sig, ret);
    if (r.cant) { last = r.cant; continue; }
    Object.assign(rec, { ret, toks: r.toks, nums: r.nums, obj: r.obj.body, ptypes: r.obj.ptypes }); last = null; break;
  }
  if (last) rec.cant = 'lifter: ' + last;
  out.push(rec);
}
for (const st of sf.statements) {
  if (ts.isFunctionDeclaration(st) && st.body && st.name) handle(st, st, st.name.text);
  else if (ts.isVariableStatement(st) && st.declarationList.declarations.length === 1) {
    const d = st.declarationList.declarations[0];
    if (d.initializer && (ts.isArrowFunction(d.initializer) || ts.isFunctionExpression(d.initializer)) && ts.isIdentifier(d.name)) handle(d.initializer, st, d.name.text);
  }
}
fs.writeFileSync(outp, JSON.stringify(out, (k, v) => typeof v === 'number' && !Number.isFinite(v) ? { $num: String(v) } : v));
