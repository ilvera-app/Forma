// src1/ts/wire.ts: JSON wire format shared by the JS checker and the Rust harness.
// undefined {"u":1}; null null; bool; string; number (finite, not -0) as number else {"n":"NaN"|"Infinity"|"-Infinity"|"-0"}; array {"a":[..]}; object {"o":[[k,v],..]}; function {"f":name}; regexp {"r":[src,flags]}; error {"e":[name,message]}
export function toWire(v: any, d = 0): any {
  if (v === undefined) return { u: 1 }; if (v === null) return null;
  if (typeof v === 'boolean' || typeof v === 'string') return v;
  if (typeof v === 'number') return Number.isFinite(v) && !Object.is(v, -0) ? v : { n: Object.is(v, -0) ? '-0' : String(v) };
  if (typeof v === 'function') return { f: 'fn' };
  if (typeof v === 'bigint') return { big: String(v) };
  if (d > 12) return { u: 1 };
  if (Array.isArray(v)) { const x = Object.keys(v).filter(k => !/^(0|[1-9]\d*)$/.test(k)); const o: any = { a: Array.from({ length: v.length }, (_, i) => toWire(v[i], d + 1)) }; if (x.length) o.x = x.map(k => [k, toWire((v as any)[k], d + 1)]); return o; }
  if (v instanceof Date) return { d: Number.isNaN(v.getTime()) ? 'NaN' : v.getTime() };
  if (v instanceof RegExp) return { r: [v.source, v.flags] };
  if (v instanceof Error) return { e: [v.name, v.message] };
  return { o: Object.keys(v).map(k => [k, toWire(v[k], d + 1)]) };
}
