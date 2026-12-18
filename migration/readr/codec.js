'use strict';
// CODEC: the exact value encoding of FORMAT.md, as JavaScript SOURCE TEXT.
// The same text is evaluated in the host (to encode generated inputs) and inside every sandbox (to decode inputs
// and encode outcomes with that realm's own Array/Object), so both sides use one definition.
const CODEC_SRC = String.raw`(function (G) {
  const f64 = new Float64Array(1), u8 = new Uint8Array(f64.buffer), HEX = '0123456789abcdef';
  const LE = new Uint8Array(new Uint16Array([1]).buffer)[0] === 1;
  function hex(v) { if (v !== v) return '7ff8000000000000'; f64[0] = v; let s = '';
    for (let k = 0; k < 8; k++) { const b = u8[LE ? 7 - k : k]; s += HEX[b >> 4] + HEX[b & 15]; } return s; }
  function unhex(h) { for (let k = 0; k < 8; k++) u8[LE ? 7 - k : k] = parseInt(h.substr(2 * k, 2), 16); return f64[0]; }
  function units(s) { const a = []; for (let i = 0; i < s.length; i++) a.push(s.charCodeAt(i)); return a; }
  function enc(v, stack) {
    stack = stack || [];
    switch (typeof v) {
      case 'number': return { n: hex(v) };
      case 'boolean': return { b: v };
      case 'string': return { s: units(v) };
      case 'undefined': return { undef: true };
      case 'object': break;
      default: return { other: typeof v };
    }
    if (v === null) return { null: true };
    if (stack.indexOf(v) >= 0) return { other: 'cycle' };
    stack.push(v);
    let out;
    if (Array.isArray(v)) { out = { a: [] }; for (let i = 0; i < v.length; i++) out.a.push(i in v ? enc(v[i], stack) : { other: 'hole' }); }
    else {
      const p = Object.getPrototypeOf(v);
      if (p !== Object.prototype && p !== null) out = { other: 'object of kind ' + ((p && p.constructor && p.constructor.name) || '?') };
      else if (Object.getOwnPropertySymbols(v).length) out = { other: 'object with symbol keys' };
      else { const r = {}; for (const k of Object.keys(v)) r[k] = enc(v[k], stack); out = { r }; }
    }
    stack.pop();
    return out;
  }
  function dec(e) {
    if ('n' in e) return unhex(e.n);
    if ('b' in e) return e.b;
    if ('s' in e) { let s = ''; for (const u of e.s) s += String.fromCharCode(u); return s; }
    if ('a' in e) { const a = []; for (const x of e.a) a.push(dec(x)); return a; }
    if ('r' in e) { const o = {}; for (const k of Object.keys(e.r)) o[k] = dec(e.r[k]); return o; }
    if ('null' in e) return null;
    if ('undef' in e) return undefined;
    throw new Error('cannot decode ' + JSON.stringify(e));
  }
  function hasOther(e) { if (!e || typeof e !== 'object') return null; if ('other' in e) return e.other;
    if (e.a) { for (const x of e.a) { const o = hasOther(x); if (o) return o; } }
    if (e.r) { for (const k of Object.keys(e.r)) { const o = hasOther(e.r[k]); if (o) return o; } } return null; }
  G.__codec = { hex, unhex, units, enc, dec, hasOther };
})(globalThis);`;

// Canonical text of an encoded value or outcome for comparing: record fields sorted (output field order is not compared).
function canon(e) {
  if (Array.isArray(e)) return e.map(canon);
  if (e && typeof e === 'object') { const o = {}; for (const k of Object.keys(e).sort()) o[k] = canon(e[k]); return o; }
  return e;
}
const canonText = e => JSON.stringify(canon(e));
const host = {}; new Function('globalThis', CODEC_SRC)(host);
module.exports = { CODEC_SRC, canon, canonText, codec: host.__codec };
