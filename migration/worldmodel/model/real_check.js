const fs = require('fs'); const L = require('./liftlib.js');
const rows = JSON.parse(fs.readFileSync((process.env.FORMA_MIGRATION_ROOT + '/slice/lifted.json'), 'utf8'));
const out = []; let same = 0, diff = 0, cant = 0;
for (const r of rows) {
  if (!r.obj) continue;
  let x; try { x = L.liftSource(r.src, r.sig, r.ret); } catch (e) { x = { cant: 'EXC ' + e.message }; }
  const rec = { repo: r.repo, name: r.name, sig: r.sig, ret: r.ret, src: r.src, ptypes: r.obj.ptypes, obj: r.obj.body };
  if (x.cant) { cant++; rec.cant = x.cant; }
  else { rec.toks = x.toks; rec.nums = x.nums; rec.fromsrc = x.obj.body; if (JSON.stringify(x.obj.body) === JSON.stringify(r.obj.body)) same++; else { diff++; rec.differs = true; } }
  out.push(JSON.stringify(rec, (k, v) => typeof v === 'number' && !Number.isFinite(v) ? { $num: String(v) } : v));
}
fs.writeFileSync('/tmp/real.jsonl', out.join('\n') + '\n');
console.log('real lifted', out.length, 'source-only lift same object', same, 'different', diff, 'cant', cant);
const d = out.map(s => JSON.parse(s)).filter(r => r.differs || r.cant).slice(0, 5);
for (const r of d) console.log(r.cant || 'DIFFERS', '|', r.src.slice(0, 200).replace(/\n/g, ' '));
