const stub = 1;
function clone(v: any, seen = new Map()): any {
  if (typeof v === 'function') { const f = function (this: any, ...a: any[]) { return v.apply(this, a); }; return f; }
  if (v === null || typeof v !== 'object') return v; if (seen.has(v)) return seen.get(v);
  if (Array.isArray(v)) { const a: any[] = new Array(v.length); seen.set(v, a); for (const k of Object.keys(v)) a[k as any] = clone(v[k], seen); return a; }
  const p = Object.getPrototypeOf(v);
  const o: any = p === null ? Object.create(null) : {}; seen.set(v, o); for (const k of Object.keys(v)) o[k] = clone(v[k], seen); return o;
}
const a = [{ x: 1 }, 's', true]; const c = clone(a); c[0].y = 2; console.log(JSON.stringify(a), JSON.stringify(c));
