// Aimed input generators for functions whose arguments must be well-formed to reach the interesting code
// (found by the weak-sample check: random inputs only made these functions throw).
import { createRequire } from 'node:module';
import { AI } from './harness.mjs';
const depRequire = createRequire(AI + '/rb1/deps/x.js');
const num = (R, hi = 20) => R.int(hi);
const ver = (R) => { const p = [num(R), num(R), num(R)]; let s = p.join('.'); if (R.r() < 0.15) s = p.slice(0, 1 + R.int(2)).join('.'); if (R.r() < 0.12) s += '-' + R.pick(['alpha', 'beta.1', 'rc.2', '0', 'x']); if (R.r() < 0.08) s += '+build.' + num(R); if (R.r() < 0.1) s = s.replace(/\d+$/, R.pick(['x', '*', 'X'])); if (R.r() < 0.05) s = 'v' + s; return s; };
const color = (R) => R.r() < 0.5 ? { L: R.r() * 100, a: R.r() * 200 - 100, b: R.r() * 200 - 100 } : R.pick([{ R: num(R, 256), G: num(R, 256), B: num(R, 256) }, { r: num(R, 256), g: num(R, 256), b: num(R, 256), a: R.r() }]);
const rangeStr = (R) => { const ops = ['', '>', '>=', '<', '<=', '=', '^', '~']; const one = () => R.pick(ops) + ver(R); const t = R.r(); if (t < 0.5) return one(); if (t < 0.7) return one() + ' ' + one(); if (t < 0.8) return ver(R) + ' - ' + ver(R); if (t < 0.9) return one() + ' || ' + one(); return R.pick(['*', 'x', '1.x', '^1.2.3', '~0.2']); };
export const AIM = {
  'compare-versions/validateAndParse': (R) => [ver(R)],
  'compare-versions/compare': (R) => [ver(R), ver(R), R.pick(['>', '>=', '=', '<', '<=', '!=', '=='])],
  'compare-versions/satisfies': (R) => [ver(R), rangeStr(R)],
  'content-type/format': (R) => [{ type: R.pick(['text/plain', 'application/json', 'a/b', 'bad type', '']), parameters: R.r() < 0.3 ? undefined : R.pick([{ charset: 'utf-8' }, { q: 'a b', x: '"' }, { 'b d': '1' }, {}]) }],
  'range-parser/format': (R) => [{ type: R.pick(['bytes', 'items', 'b y']), ranges: R.pick([[{ start: 0, end: 5 }], [{ start: 3, end: 3 }, { start: 10, end: 20 }], [], [{ start: -1, end: 2 }], [{ start: 5, end: 1 }], [{ start: 1.5, end: 3 }]]) }],
  'tinyduration/parse': (R) => [R.pick(['P1Y2M3DT4H5M6S', 'PT1.5S', 'P1W', 'P0D', 'PT0S', 'P1Y', 'P3DT12H', 'PT1,5S', '-P1D', 'P1.5Y', 'P', 'PT', 'P1DT', 'P1Y2.5M3.5D', 'PT0.001S', 'P99999Y'])],
  'fast-diff/make_edit_splice': (R) => { const s = () => R.pick(['', 'a', 'ab', 'abc', '\ud83d', '\ude00', 'x\ud83d', '\ude00y', 'hello', 'wor']); return [s(), s(), s(), s()]; },
  'shell-quote/closesAnsiC': (R) => { const bodies = ["abc'", "a\'b'", "abc", "a\\", "\x41'", "'", "\\'"]; const s = R.pick(['', 'x', "$'"]) + R.pick(bodies); return [s, R.r() < 0.7 ? Math.max(0, s.indexOf("$'")) : R.int(s.length + 1)]; },
  'color-diff/ciede2000': (R) => [color(R), color(R), R.pick([undefined, { R: 255, G: 255, B: 255 }, { r: 0, g: 0, b: 0 }])],
  'jsonpointer/escapeReplacer': (R) => [R.pick(['~0', '~1', '~2', '', 'x', '~'])],
  'leb128/read': (R) => [new (depRequire('buffer-pipe'))(Buffer.from(Array.from({ length: R.int(5) }, () => R.int(256))))],
  'leb128/readBn': (R) => [new (depRequire('buffer-pipe'))(Buffer.from(Array.from({ length: R.int(5) }, () => R.int(256))))],
  'leb128/write': (R) => [R.pick([0, 1, 127, 128, 300, 16384, 2 ** 31, 123456789, '999999999999', -1, -129, -128, 64, 63, -64, -65, 8191, -8192]), new (depRequire('buffer-pipe'))()],
};
