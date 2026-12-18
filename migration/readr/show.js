'use strict';
// SHOW: print wish-file cases in readable form (for looking at real examples). Usage: node show.js WISH.json [FUNCTION] [COUNT]
const fs = require('fs');
const { codec } = require('./codec.js');
function txt(e) {
  if ('n' in e) { const v = codec.unhex(e.n); return Object.is(v, -0) ? '-0' : String(v); }
  if ('b' in e) return String(e.b);
  if ('s' in e) return JSON.stringify(codec.dec(e));
  if ('a' in e) return '[' + e.a.map(txt).join(', ') + ']';
  if ('r' in e) return '{' + Object.keys(e.r).map(k => k + ': ' + txt(e.r[k])).join(', ') + '}';
  if ('null' in e) return 'null';
  if ('undef' in e) return 'undefined';
  return JSON.stringify(e);
}
function outTxt(o) {
  let s = o.throw ? 'THROWS ' + (o.throw.user ? o.throw.user.name + '(' + JSON.stringify(codec.dec({ s: o.throw.user.message })) + ')' : o.throw.engine ? 'engine ' + o.throw.engine : txt(o.throw.value)) : ('ret' in o ? txt(o.ret) : '(void)');
  if (o.mut) s += '  CHANGES ' + o.mut.map(m => 'arg' + m[0] + '=' + txt(m[1])).join(', ');
  return s;
}
if (require.main === module) {
  const [, , file, fname, count] = process.argv;
  const w = JSON.parse(fs.readFileSync(file, 'utf8'));
  for (const f of w.functions) {
    if (fname && fname !== '*' && f.name !== fname) continue;
    console.log('== ' + f.name + '(' + f.params.map(p => p.name).join(', ') + ')  cases ' + f.cases.length);
    const n = +(count || 12); const step = Math.max(1, Math.floor(f.cases.length / n));
    for (let i = 0; i < f.cases.length && i / step < n; i += step) console.log('  ' + f.cases[i].in.map(txt).join(', ').slice(0, 120) + '  ->  ' + outTxt(f.cases[i].out).slice(0, 120));
  }
  for (const c of w.cant) console.log('CANT ' + c.name + ': ' + c.reason);
}
module.exports = { txt, outTxt };
