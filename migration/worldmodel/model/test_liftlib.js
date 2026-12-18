const L = require('./liftlib.js');
const tests = [
  ['(quarter) => quarter - 1', ['number'], 'number'],
  ['export function isLeapYearIndex(year: number): boolean {\n  return year % 400 === 0 || (year % 4 === 0 && year % 100 !== 0); // comment\n}', ['number'], 'boolean'],
  ['function special(number: number): boolean {\n  const small = number % 10 === 0;\n  if (small) { return true; }\n  return (number > 10 && number < 20) as boolean;\n}', ['number'], 'boolean'],
  ['(a: number, b: number): number => { const t = a * 1_000 + 0x10; return t > b ? t : -b; }', ['number','number'], 'number'],
];
for (const [src, sig, ret] of tests) { const r = L.liftSource(src, sig, ret); console.log(JSON.stringify(r.cant || {norm: r.norm, toks: r.toks.join(' '), nums: r.nums, size: JSON.stringify(r.obj.body).length})); }
