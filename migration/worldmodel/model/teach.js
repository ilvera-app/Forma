// TEACHER: lift every generated source with the REAL lifter; write result next to the source.
const fs = require('fs'); const L = require('./liftlib.js');
const [,, inp, outp] = process.argv;
const out = [];
for (const line of fs.readFileSync(inp, 'utf8').split('\n')) {
  if (!line) continue;
  const e = JSON.parse(line);
  let r;
  try { r = L.liftSource(e.src, e.sig, e.ret); } catch (x) { r = { cant: 'EXC ' + x.message }; }
  const rec = { seed: e.seed, sig: e.sig, ret: e.ret, src: e.src };
  if (r.cant) rec.cant = r.cant; else { rec.toks = r.toks; rec.nums = r.nums; rec.obj = r.obj.body; rec.ptypes = r.obj.ptypes; }
  rec.expect = e.expect;
  out.push(JSON.stringify(rec, (k, v) => typeof v === 'number' && !Number.isFinite(v) ? { $num: String(v) } : v));
}
fs.writeFileSync(outp, out.join('\n') + '\n');
