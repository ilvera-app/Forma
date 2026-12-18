// cp1/lib/codec.mjs: LOSSLESS value codec (JS value <-> JSON-safe tagged form) + comparison with a "first differing path" + wildcards.
// Tags (a plain JSON value is only used where it is exact):
//  {"$u":1} undefined | {"$n":"NaN"|"Infinity"|"-Infinity"|"-0"} | {"$b":"123"} bigint | {"$s":[code units]} string with a lone surrogate
//  {"$a":[],"$len":n,"$sp":[[i,v]]} huge sparse array
//  {"$a":[..],"$h":[hole indexes],"$x":[[k,v]]} array with holes / extra props (dense plain arrays stay plain JSON arrays)
//  {"$o":[[k,v],..],"$p":"null"|"ClassName"} object, KEY ORDER kept (always this form: plain {} is never used)
//  {"$m":[[k,v]]} Map | {"$set":[..]} Set | {"$d":ms|"NaN"} Date | {"$r":[src,flags]} RegExp | {"$e":[name,message]} Error
//  {"$f":name} function | {"$t":[kind,[numbers]]} typed array / Buffer | {"$box":[type,value]} boxed | {"$sym":desc} | {"$cyc":1} cycle or depth cut
//  {"$any":1} WILDCARD (only inside recordings: matches anything)
const isLone = (s) => { for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); if (c >= 0xD800 && c <= 0xDBFF) { const d = s.charCodeAt(i + 1); if (d >= 0xDC00 && d <= 0xDFFF) { i++; continue; } return true; } if (c >= 0xDC00 && c <= 0xDFFF) return true; } return false; };
export function enc(v, d = 0, seen = new Set()) {
  if (v === undefined) return { $u: 1 };
  if (v === null || typeof v === 'boolean') return v;
  if (typeof v === 'number') return Number.isFinite(v) && !Object.is(v, -0) ? v : { $n: Object.is(v, -0) ? '-0' : String(v) };
  if (typeof v === 'string') return isLone(v) ? { $s: Array.from({ length: v.length }, (_, i) => v.charCodeAt(i)) } : v;
  if (typeof v === 'bigint') return { $b: String(v) };
  if (typeof v === 'symbol') return { $sym: String(v.description ?? '') };
  if (typeof v === 'function') return { $f: v.name || '' };
  if (d > 14 || seen.has(v)) return { $cyc: 1 };
  seen.add(v);
  try {
    if (Array.isArray(v) && v.length > 5000) {   // huge (sparse) array: only the present indexes are written
      const idx = Object.keys(v).filter(k => /^(0|[1-9]\d*)$/.test(k)); if (idx.length > 5000) return { $cyc: 1 };
      return { $a: [], $len: v.length, $sp: idx.slice(0, 5000).map(k => [Number(k), enc(v[k], d + 1, seen)]) };
    }
    if (Array.isArray(v)) {
      const holes = []; const items = [];
      for (let i = 0; i < v.length; i++) { if (!(i in v)) { holes.push(i); items.push({ $u: 1 }); } else items.push(enc(v[i], d + 1, seen)); }
      const extra = Object.keys(v).filter(k => !/^(0|[1-9]\d*)$/.test(k));
      if (!holes.length && !extra.length) return items;
      const o = { $a: items }; if (holes.length) o.$h = holes; if (extra.length) o.$x = extra.map(k => [k, enc(v[k], d + 1, seen)]); return o;
    }
    if (Object.prototype.toString.call(v) === '[object Date]') return { $d: Number.isNaN(v.getTime()) ? 'NaN' : v.getTime() };
    if (v instanceof RegExp) return { $r: [v.source, v.flags] };
    if (v instanceof Error) return { $e: [v.name, v.message] };
    if (v instanceof Map) return { $m: [...v.entries()].map(([k, x]) => [enc(k, d + 1, seen), enc(x, d + 1, seen)]) };
    if (v instanceof Set) return { $set: [...v].map(x => enc(x, d + 1, seen)) };
    if (ArrayBuffer.isView(v) && !(v instanceof DataView)) return { $t: [v.constructor.name, Array.from(v, x => typeof x === 'bigint' ? Number(x) : x)] };
    if (v instanceof String) return { $box: ['str', enc(String(v), d + 1, seen)] };
    if (v instanceof Number) return { $box: ['num', enc(Number(v), d + 1, seen)] };
    if (v instanceof Boolean) return { $box: ['bool', v.valueOf()] };
    const proto = Object.getPrototypeOf(v);
    const o = { $o: Object.keys(v).map(k => [k, enc(v[k], d + 1, seen)]) };
    if (proto === null) o.$p = 'null'; else if (proto !== Object.prototype) o.$p = (proto.constructor && proto.constructor.name) || '?';
    return o;
  } finally { seen.delete(v); }
}
const cu = (a) => String.fromCharCode(...a);
export function dec(w) {
  if (w === null || typeof w !== 'object') return w;
  if (Array.isArray(w)) return w.map(dec);
  if ('$u' in w) return undefined;
  if ('$n' in w) return w.$n === 'NaN' ? NaN : w.$n === 'Infinity' ? Infinity : w.$n === '-Infinity' ? -Infinity : -0;
  if ('$b' in w) return BigInt(w.$b);
  if ('$s' in w) return cu(w.$s);
  if ('$sym' in w) return Symbol(w.$sym);
  if ('$f' in w) { const f = function () { return undefined; }; Object.defineProperty(f, 'name', { value: w.$f }); return f; }
  if ('$a' in w && '$len' in w) { const a = []; a.length = Math.min(w.$len, 4294967295); for (const [i, x] of w.$sp) a[i] = dec(x); return a; }
  if ('$a' in w) { const a = w.$a.map(dec); for (const i of w.$h || []) delete a[i]; for (const [k, x] of w.$x || []) a[k] = dec(x); return a; }
  if ('$d' in w) return new Date(w.$d === 'NaN' ? NaN : w.$d);
  if ('$r' in w) return new RegExp(w.$r[0], w.$r[1]);
  if ('$e' in w) { const e = new Error(w.$e[1]); e.name = w.$e[0]; return e; }
  if ('$m' in w) return new Map(w.$m.map(([k, x]) => [dec(k), dec(x)]));
  if ('$set' in w) return new Set(w.$set.map(dec));
  if ('$t' in w) { const C = globalThis[w.$t[0]] || Uint8Array; return C.from(w.$t[1]); }
  if ('$box' in w) return w.$box[0] === 'str' ? new String(dec(w.$box[1])) : w.$box[0] === 'num' ? new Number(dec(w.$box[1])) : new Boolean(w.$box[1]);
  if ('$cyc' in w) return {};
  if ('$o' in w) { const o = w.$p === 'null' ? Object.create(null) : {}; for (const [k, x] of w.$o) o[k] = dec(x); return o; }
  return w;
}
export const key = (w) => JSON.stringify(w);
// first differing path between a recorded form (want, may hold {"$any":1}) and a candidate's form (got). null = equal.
export function firstDiff(want, got, path = '$') {
  if (want && typeof want === 'object' && !Array.isArray(want) && '$any' in want) return null;
  if (want && got && typeof want === 'object' && typeof got === 'object' && '$f' in want && '$f' in got) return null;   // function values: kind only (names and source text are not reproducible)
  if (Array.isArray(want) || Array.isArray(got)) {
    if (!Array.isArray(want) || !Array.isArray(got)) return path;
    if (want.length !== got.length) return path + '.length';
    for (let i = 0; i < want.length; i++) { const r = firstDiff(want[i], got[i], path + '[' + i + ']'); if (r) return r; }
    return null;
  }
  if (want && typeof want === 'object') {
    if (!got || typeof got !== 'object') return path;
    const kw = Object.keys(want), kg = Object.keys(got);
    if (kw.join('\u0000') !== kg.join('\u0000')) { const t = kw.find((k, i) => k !== kg[i]) ?? kg.find(k => !kw.includes(k)); return path + '.' + (t ?? '?'); }
    for (const k of kw) { const r = firstDiff(want[k], got[k], path + '.' + k); if (r) return r; }
    return null;
  }
  return Object.is(want, got) ? null : path;
}
// "engine" errors (V8 message text): compare the NAME only, as src1/lw1 do (limit printed in every report)
const ENGINE = /^(TypeError|RangeError|ReferenceError|SyntaxError)$/;
const ENGINE_MSG = /(Cannot |is not |not defined|Invalid |Unexpected |of undefined|of null|Maximum call|not iterable|Unterminated|Illegal)/;
export const isEngineErr = (name, msg) => ENGINE.test(name) && ENGINE_MSG.test(msg);
// compare outcomes: {ok: wire} | {throw:{name,msg}}
export function outcomeDiff(want, got) {
  if (want && want.$throw) {
    if (!(got && got.$throw)) return 'out';
    if (want.$throw.name !== got.$throw.name) return 'out.name';
    if (want.$throw.engine || got.$throw.engine) return null;
    if (want.$throw.msg !== got.$throw.msg) return 'out.msg';
    return null;
  }
  if (got && got.$throw) return 'out';
  return firstDiff(want.ok, got.ok, 'out');
}
