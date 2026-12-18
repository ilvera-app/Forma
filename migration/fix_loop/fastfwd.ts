// speed1/fastfwd.ts: same network as model.ts forward(), bit-identical numbers, but
//  (1) ROW cache: layers 1-2 of one example row depend only on that row (not on the other rows), so the post-ReLU row vector is cached by a
//      semantic row key (result type, entry, the last 4 variables with type and value). Rows repeat a lot between sibling wishes and between rounds.
//  (2) whole-wish cache (persistent over builds and programs): key = list of row keys.
//  (3) an encoded row is made by encodeWish on a one-row wish (identical floats), then layers 1-2 with the same float32 add order as the original.
import { encodeWish, NROWS, RF, NV, pickRows } from './enc.ts';
import type { Wish } from './enc.ts';
import { ser } from '../toyworld/core1/core.ts';
import { tkey } from '../toyworld/core1/core.ts';
import { IDEAS } from '../toyworld/core1/core.ts';
import type { Model, Out } from './model.ts';

const SK = Symbol('k');
export function serC(v: any): string { if (typeof v !== 'object' || v === null) return ser(v); let s = v[SK]; if (s === undefined) { s = ser(v); try { v[SK] = s; } catch { } } return s; }
export const entKey = (en: any): string => { let s = en[SK]; if (s === undefined) { s = entKey0(en); try { en[SK] = s; } catch { } } return s; };
const entKey0 = (en: any): string => en.k === 'eq' ? 'e' + serC(en.v) : en.k === 'any' ? 'a' : en.k === 'pred' ? 'p' + en.d : JSON.stringify(en, (_k, v) => typeof v === 'function' ? undefined : typeof v === 'number' && !Number.isFinite(v) ? String(v) : v);
export class FastNet {
  rowCache = new Map<string, Float32Array>(); wishCache = new Map<string, Out>();
  nRowHit = 0; nRowMiss = 0; nWishHit = 0; nWishMiss = 0; msFwd = 0;
  private X = new Float32Array(NROWS * RF);
  private h1: Float32Array; private tmp: Float32Array;
  m: Model; constructor(m: Model) { this.m = m; this.h1 = new Float32Array(m.H); this.tmp = new Float32Array(m.H); }
  rowKeys(w: Wish): string[] {
    const rows = pickRows(w.envs.length), vs = w.ctx.slice(-NV), rt = tkey(w.rt), tk = vs.map(([, t]) => tkey(t));
    return rows.map(q => { let k = rt + '|' + entKey(w.entries[q]); const env = w.envs[q]; for (let j = 0; j < vs.length; j++) k += '|' + tk[j] + serC(env[vs[j][0]]); return k; });
  }
  row(w: Wish, q: number, key: string): Float32Array {
    let r = this.rowCache.get(key); if (r) { this.nRowHit++; return r; }
    this.nRowMiss++;
    const m = this.m, H = m.H, W1 = m.W1, W2 = m.W2, h1 = this.h1;
    const X = encodeWish({ ctx: w.ctx, rt: w.rt, envs: [w.envs[q]], entries: [w.entries[q]] }, this.X);
    h1.set(m.b1);
    for (let i = 0; i < RF; i++) { const xv = X[i]; if (xv === 0) continue; const o = i * H; for (let j = 0; j < H; j++) h1[j] += xv * W1[o + j]; }
    for (let j = 0; j < H; j++) if (h1[j] < 0) h1[j] = 0;
    r = new Float32Array(H); r.set(m.b2);
    for (let i = 0; i < H; i++) { const xv = h1[i]; if (xv === 0) continue; const o = i * H; for (let j = 0; j < H; j++) r[j] += xv * W2[o + j]; }
    for (let j = 0; j < H; j++) if (!(r[j] > 0)) r[j] = 0;
    if (this.rowCache.size > 200000) this.rowCache.clear();
    this.rowCache.set(key, r); return r;
  }
  forward(w: Wish): Out {
    const keys = this.rowKeys(w); const wk = keys.join('\n');
    const hit = this.wishCache.get(wk); if (hit) { this.nWishHit++; return hit; }
    this.nWishMiss++;
    const m = this.m, H = m.H, nrows = w.envs.length; const n = Math.max(1, Math.min(nrows, NROWS));
    const rows = pickRows(w.envs.length);
    const mean = new Float32Array(H), mx = new Float32Array(H).fill(-1e9);
    for (let r = 0; r < n; r++) {
      const v = this.row(w, rows[r], keys[r]);
      for (let j = 0; j < H; j++) { const x = v[j]; mean[j] += x / n; if (x > mx[j]) mx[j] = x; }
    }
    const G = 2 * H, g = new Float32Array(G); g.set(m.b3); const W3 = m.W3;
    for (let i = 0; i < G; i++) { const xv = i < H ? mean[i] : mx[i - H]; if (xv === 0) continue; const o = i * G; for (let j = 0; j < G; j++) g[j] += xv * W3[o + j]; }
    for (let j = 0; j < G; j++) if (g[j] < 0) g[j] = 0;
    const NO = IDEAS.length + 1, out = new Float32Array(NO); out.set(m.b4); const W4 = m.W4;
    for (let i = 0; i < G; i++) { const xv = g[i]; if (xv === 0) continue; const o = i * NO; for (let j = 0; j < NO; j++) out[j] += xv * W4[o + j]; }
    const res: Out = { logits: Array.from(out.subarray(0, IDEAS.length)), size: out[IDEAS.length], g };
    if (this.wishCache.size > 100000) this.wishCache.clear();
    this.wishCache.set(wk, res); return res;
  }
}
