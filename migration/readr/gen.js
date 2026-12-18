'use strict';
// GEN: input maker. Seeded (same seed -> same inputs). Produces plain host values for a FORMAT.md type descriptor.
const { codec } = require('./codec.js');

function makeRng(seed) {
  let s = seed >>> 0;
  return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const SPECIAL_NUM = [0, -0, NaN, Infinity, -Infinity, 1, -1, 2, -2, 3, 0.5, -0.5, 1.5, -1.5, 2.5, -2.5, 0.49999999999999994, 0.1, 0.2, 0.30000000000000004,
  1.005, 2.675, 0.125, 0.625, 1.125, 10.5, 0.045, 0.01, 0.05, 0.15, 0.99, 1.99, 10, 100, 255, 256, 1000, 1e6, 1e21, 1e-7, 1e-10, 5e-324, -5e-324, 2.220446049250313e-16, 2.2250738585072014e-308,
  1.7976931348623157e308, -1.7976931348623157e308, 2147483647, -2147483648, 4294967295, 4294967296, 9007199254740991, 9007199254740992,
  -9007199254740991, 4503599627370495.5, 1e300, -1e300, 7, 12, 31, 60, 365];
const SPECIAL_STR = ['', ' ', 'a', 'A', 'z', 'ab', 'abc', 'Abc', 'ABC', 'aBc', 'hello', 'Hello World', 'hello world', '  hello  ', 'hello_world',
  'helloWorld', 'HelloWorld', 'hello-world', 'HTTPServer', 'a,b,c', 'a,,b', ',', 'a b  c', '1', '0', '-1', '-0', '42', ' true ', 'undefined', 'null', 'NaN', '12345678901234567890', '9007199254740993', '3.14', '1e3', ' 12 ', '0x1f', 'abc123',
  '\t\n', '\n', 'line1\nline2', 'a b', '﻿x　', '\x1c\x85y', '  ', '\r\n\v\f', 'é', 'é', 'ß', 'İ', 'ǅ', 'Σ', 'ﬃ', '中文字', '😀', 'a😀b', '😀😀', '👍🏽', '👨‍👩‍👧', '\ud83d', '\ude00', 'x\ud800y',
  '🇫🇷', '𐐨x', 'x𐐨', 'Ω≈ç√', '<a href="x">&amp;</a>', "'q'", '"dq"', '\\', '%20', 'aaaa', 'abba', 'racecar', 'A man, a plan', 'x'.repeat(300), 'ab'.repeat(70) + '😀'];
const CHARS = ['a', 'b', 'c', 'e', 'z', 'A', 'B', 'Z', '0', '1', '9', ' ', ' ', '-', '_', ',', '.', '/', ':', 'é', 'ß', '中', '😀', '👍', '\ud83d', '\n', 'x', 'y'];

// constants and special values taken in turns, so the first few of the list hold both kinds
function mix(a, b) { const o = []; for (let i = 0; i < Math.max(a.length, b.length); i++) { if (i < a.length) o.push(a[i]); if (i < b.length) o.push(b[i]); } return o; }
class Gen {
  constructor(seed, nums, strs) {
    this.r = makeRng(seed);
    const nv = [];
    for (const c of nums || []) nv.push(c, c - 1, c + 1, -c, c + 0.5, c - 0.5);
    this.cnums = [...new Set(nv)].slice(0, 60);
    const sv = [];
    for (const c of strs || []) sv.push(c, c + 'x', 'x' + c, c + c, c.toUpperCase(), c.slice(1), 'a' + c + 'b', c + ' ' + c, ' ' + c, c + ' ', '\t' + c + '\n', c.toLowerCase());
    this.cstrs = [...new Set(sv)].slice(0, 80);
    this.cchars = [...new Set((strs || []).join(''))].slice(0, 20);
  }
  pick(a) { return a[Math.floor(this.r() * a.length)]; }
  int(lo, hi) { return lo + Math.floor(this.r() * (hi - lo + 1)); }
  num() {
    const r = this.r();
    if (r < 0.22) return this.pick(SPECIAL_NUM);
    if (r < 0.48) return this.int(-10, 20);
    if (r < 0.60 && this.cnums.length) return this.pick(this.cnums);
    if (r < 0.65) return this.int(-400, 400) / 4;
    if (r < 0.70) return this.int(-20000, 20000) / 100;
    if (r < 0.80) return (this.r() - 0.5) * Math.pow(10, this.int(-6, 18));
    if (r < 0.88) { const b = Buffer.alloc(8); for (let i = 0; i < 8; i++) b[i] = this.int(0, 255); return b.readDoubleBE(); }
    return this.int(-100000, 100000);
  }
  str() {
    const r = this.r();
    if (r < 0.25) return this.pick(SPECIAL_STR);
    if (r < 0.40 && this.cstrs.length) return this.pick(this.cstrs);
    const n = this.r() < 0.9 ? this.int(0, 10) : this.int(11, 60);
    const pool = this.cchars.length && this.r() < 0.5 ? CHARS.concat(this.cchars, this.cchars) : CHARS;
    let s = '';
    for (let i = 0; i < n; i++) s += (this.cstrs.length && this.r() < 0.08) ? this.pick(this.cstrs) : this.pick(pool);
    return s;
  }
  len() { const r = this.r(); return r < 0.12 ? 0 : r < 0.8 ? this.int(1, 5) : r < 0.95 ? this.int(6, 10) : this.int(11, 40); }
  value(T) {
    switch (T.t) {
      case 'number': return this.num();
      case 'boolean': return this.r() < 0.5;
      case 'string': return this.str();
      case 'null': return null;
      case 'undefined': return undefined;
      case 'never': return undefined;
      case 'lit': return codec.dec(T.v);
      case 'union': return this.value(this.pick(T.of));
      case 'tuple': return T.of.map(x => this.value(x));
      case 'array': {
        const n = this.len();
        if (this.r() < 0.25) { const pool = [0, 1, 2].map(() => this.value(T.of)); return Array.from({ length: n }, () => this.pick(pool)); }
        return Array.from({ length: n }, () => this.value(T.of));
      }
      case 'record': {
        const o = {};
        for (const f of T.fields) { if (f.optional && this.r() < 0.3) continue; o[f.name] = this.value(f.type); }
        return o;
      }
      default: throw new Error('cannot generate type ' + T.t);
    }
  }
  // special values of a type (boundaries, the function's own constants)
  specials(T, depth = 0) {
    switch (T.t) {
      case 'number': return mix(this.cnums, SPECIAL_NUM);
      case 'boolean': return [true, false];
      case 'string': return mix(this.cstrs, SPECIAL_STR);
      case 'null': return [null];
      case 'undefined': case 'never': return [undefined];
      case 'lit': return [codec.dec(T.v)];
      case 'union': return [].concat(...T.of.map(x => this.specials(x, depth)));
      case 'tuple': { const out = []; T.of.forEach((x, i) => { for (const s of this.specials(x, depth + 1).slice(0, 12)) out.push(T.of.map((y, j) => j === i ? s : this.value(y))); }); return out; }
      case 'array': {
        const es = depth > 1 ? [] : this.specials(T.of, depth + 1);
        const out = [[]];
        if (T.of.t === 'number') { const S6 = [0, -0, NaN, Infinity, -Infinity, 1]; for (const x of S6) for (const y of S6) out.push([x, y]); }
        for (const s of es.slice(0, 40)) out.push([s]);
        for (let k = 0; k < 15 && es.length; k++) out.push([this.pick(es), this.pick(es)], [this.pick(es), this.value(T.of), this.pick(es)]);
        const a = Array.from({ length: 6 }, () => this.value(T.of)); out.push(a, a.concat(a), [a[0], a[0], a[0]]);
        return out;
      }
      case 'record': {
        const out = [];
        T.fields.forEach((f, i) => {
          const sp = depth > 1 ? [this.value(f.type)] : this.specials(f.type, depth + 1).slice(0, 30);
          for (const s of sp) { const o = this.value(T); o[f.name] = s; out.push(o); }
          if (f.optional) { const o = this.value(T); delete o[f.name]; out.push(o); }
        });
        return out;
      }
      default: throw new Error('cannot generate type ' + T.t);
    }
  }
}
module.exports = { Gen, makeRng, SPECIAL_NUM, SPECIAL_STR };
