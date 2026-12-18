'use strict';
// LIFT_FILE: lift every top-level function of a .ts file (number/boolean parameters and return type written out) with a lifter.
// Usage: node lift_file.js FILE.ts OUT.json [LIB]     LIB = path of the lifter library (default: ./liftlib.js = lang2; ../model/liftlib.js = old)
// Output rows have the same shape as slice/lifted.json: {name, src, sig, ret, obj} or {name, src, cant}.
const ts = require('typescript'); const fs = require('fs'); const path = require('path');
const [,, file, outp, libArg] = process.argv;
const L = require(path.resolve(libArg || path.join(__dirname, 'liftlib.js')));
const text = fs.readFileSync(file, 'utf8');
const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS);
const kind = t => t === 'number' ? 'number' : t === 'boolean' ? 'boolean' : null;
const out = [];
for (const st of sf.statements) {
  if (!(ts.isFunctionDeclaration(st) && st.body && st.name)) continue;
  const src = text.slice(st.getStart(sf), st.getEnd());
  const sig = st.parameters.map(p => p.type ? kind(p.type.getText(sf)) : null);
  const ret = st.type ? kind(st.type.getText(sf)) : null;
  const row = { name: st.name.text, src, sig, ret };
  if (sig.some(x => !x) || !ret) row.cant = 'signature is not number/boolean';
  else { const r = L.liftSource(src, sig, ret); if (r.cant) row.cant = r.cant; else row.obj = r.obj; }
  out.push(row);
}
fs.writeFileSync(outp, JSON.stringify(out, (k, v) => (typeof v === 'number' && !Number.isFinite(v)) ? { $num: String(v) } : v));
const ok = out.filter(r => r.obj).length;
console.log(path.basename(file), 'functions', out.length, 'lifted', ok, "can't", out.length - ok);
for (const r of out) if (r.cant) console.log("  can't", r.name, ':', r.cant);
