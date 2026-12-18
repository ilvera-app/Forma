// cp1/lib/pins.mjs: pin the clock and Math.random for recording and replay (import this BEFORE loading any library). Installed after lw1's own harness pins.
import '../../lw1/ts/harness.mjs';
const RealDate = Object.getPrototypeOf(globalThis.Date);
export const PIN = { now: 1700000000000, seed: 123456789 };
globalThis.Date = class PDate extends RealDate { constructor(...a) { if (a.length === 0) super(PIN.now); else super(...a); } static now() { return PIN.now; } };
let rs = PIN.seed;
export const reseed = () => { rs = PIN.seed; };
Math.random = () => { rs ^= rs << 13; rs >>>= 0; rs ^= rs >>> 17; rs ^= rs << 5; rs >>>= 0; return rs / 4294967296; };
export const RealDateClass = RealDate;
// ---- prototype guard: some libraries (jsonpointer set) can POLLUTE Object.prototype; that is behaviour (recorded as "pollutes"), and must be undone after every call
const PROTOS = [Object.prototype, Array.prototype, Function.prototype, String.prototype, Number.prototype, Boolean.prototype];
const snap = () => PROTOS.map(p => new Map(Reflect.ownKeys(p).map(k => [k, Object.getOwnPropertyDescriptor(p, k)])));
const BASE = snap();
// also the function OBJECTS hanging on those prototypes (set(obj,'/toString/call',x) writes a property onto Object.prototype.toString itself)
const FNS = []; PROTOS.forEach(p => { for (const k of Reflect.ownKeys(p)) { const d = Object.getOwnPropertyDescriptor(p, k); if (d && typeof d.value === 'function') FNS.push(d.value); } });
const FBASE = FNS.map(f => new Map(Reflect.ownKeys(f).map(k => [k, Object.getOwnPropertyDescriptor(f, k)])));
export function protoCheckAndRestore() {
  const polluted = [];
  PROTOS.forEach((p, i) => {
    const base = BASE[i]; const keys = Reflect.ownKeys(p);
    let changed = keys.length !== base.size;
    if (!changed) for (const k of keys) { const d = Object.getOwnPropertyDescriptor(p, k); const b = base.get(k); if (!b || !Object.is(d.value, b.value) || d.get !== b.get || d.set !== b.set) { changed = true; break; } }
    if (!changed) return;
    for (const k of keys) if (!base.has(k)) { polluted.push(PROTOS_NAMES[i] + '.' + String(k)); try { delete p[k]; } catch { } }
    for (const [k, b] of base) { const d = Object.getOwnPropertyDescriptor(p, k); if (!d || !Object.is(d.value, b.value) || d.get !== b.get || d.set !== b.set) { polluted.push(PROTOS_NAMES[i] + '.' + String(k) + '(changed)'); Object.defineProperty(p, k, b); } }
  });
  FNS.forEach((f, i) => {
    const base = FBASE[i]; const keys = Reflect.ownKeys(f); let changed = keys.length !== base.size;
    if (!changed) for (const k of keys) { const d = Object.getOwnPropertyDescriptor(f, k); const b = base.get(k); if (!b || !Object.is(d.value, b.value) || d.get !== b.get || d.set !== b.set) { changed = true; break; } }
    if (!changed) return;
    for (const k of keys) if (!base.has(k)) { polluted.push('fn:' + (f.name || '?') + '.' + String(k)); try { delete f[k]; } catch { } }
    for (const [k, b] of base) { const d = Object.getOwnPropertyDescriptor(f, k); if (!d || !Object.is(d.value, b.value)) { polluted.push('fn:' + (f.name || '?') + '.' + String(k) + '(changed)'); try { Object.defineProperty(f, k, b); } catch { } } }
  });
  return polluted;
}
const PROTOS_NAMES = ['Object', 'Array', 'Function', 'String', 'Number', 'Boolean'];
