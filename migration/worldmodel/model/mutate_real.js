// real-style variants: take each REAL function's text, change 1-3 numbers/operators, lift the new text with the real lifter (the teacher)
const fs = require('fs'); const L = require('./liftlib.js');
let seed = 777; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const pick = a => a[Math.floor(rnd() * a.length)];
const real = fs.readFileSync('data/real.jsonl', 'utf8').trim().split('\n').map(l => JSON.parse(l));
const out = []; let tried = 0, cant = 0;
for (const r of real) {
  for (let v = 0; v < 25; v++) {
    let src = r.src; const nedit = 1 + Math.floor(rnd() * 3);
    for (let e = 0; e < nedit; e++) {
      const kind = rnd();
      if (kind < 0.4) { // a number
        const re = /(?<![\w.$])\d[\d_]*(?:\.\d+)?(?![\w.])/g; const ms = [...src.matchAll(re)]; if (!ms.length) continue; const m = pick(ms);
        const old = Number(m[0].replace(/_/g, '')); const nv = pick([old + 1, old - 1, old * 2, Math.floor(rnd() * 100), Math.floor(rnd() * 2000), 0, 1, 10, 60, 100, 365, 1000]);
        src = src.slice(0, m.index) + String(Math.abs(nv)) + src.slice(m.index + m[0].length);
      } else if (kind < 0.7) { // comparison
        const re = /(<=|>=|===|!==|<|>)/g; const ms = [...src.matchAll(re)]; if (!ms.length) continue; const m = pick(ms);
        const cls = ['<', '<=', '>', '>='].includes(m[0]) ? ['<', '<=', '>', '>='] : ['===', '!=='];
        src = src.slice(0, m.index) + pick(cls) + src.slice(m.index + m[0].length);
      } else { // arithmetic
        const re = /(?<=[\w)\] ]) ([-+*\/%]) (?=[\w(P])/g; const ms = [...src.matchAll(re)].filter(m => !src.slice(Math.max(0, m.index - 2), m.index + 3).includes('//') && !src.slice(Math.max(0, m.index - 2), m.index + 3).includes('/*')); if (!ms.length) continue; const m = pick(ms);
        src = src.slice(0, m.index) + ' ' + pick(['+', '-', '*', '%', '/']) + ' ' + src.slice(m.index + m[0].length);
      }
    }
    if (src === r.src) continue; tried++;
    let x; try { x = L.liftSource(src, r.sig, r.ret); } catch (e) { x = { cant: 'EXC' }; }
    if (x.cant) { cant++; continue; }
    out.push(JSON.stringify({ seed: out.length, sig: r.sig, ret: r.ret, src, toks: x.toks, nums: x.nums, obj: x.obj.body, ptypes: x.obj.ptypes, expect: x.obj.body }, (k, vv) => typeof vv === 'number' && !Number.isFinite(vv) ? { $num: String(vv) } : vv));
  }
}
fs.writeFileSync('data/t_realmut.jsonl', out.join('\n') + '\n');
console.log('variants tried', tried, 'lifter refused', cant, 'kept', out.length);
