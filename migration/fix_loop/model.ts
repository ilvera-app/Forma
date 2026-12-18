// split1/model.ts: the tiny model run in plain TypeScript (weights exported by train.py to model.json).
// input: encoded wish (NROWS x RF floats) + number of rows. output: probabilities over the 31 ideas + predicted log(1+size).
import { readFileSync } from 'node:fs';
import { NROWS, RF } from '../toyworld/split1/enc.ts';
import { IDEAS } from '../toyworld/core1/core.ts';

export type Model = { H: number; W1: Float32Array; b1: Float32Array; W2: Float32Array; b2: Float32Array; W3: Float32Array; b3: Float32Array; W4: Float32Array; b4: Float32Array };
const flat = (a: number[][] | number[]): Float32Array => Float32Array.from((a as any[]).flat());
export function loadModel(path: string): Model {
  const j = JSON.parse(readFileSync(path, 'utf8'));
  return { H: j.H, W1: flat(j.W1), b1: flat(j.b1), W2: flat(j.W2), b2: flat(j.b2), W3: flat(j.W3), b3: flat(j.b3), W4: flat(j.W4), b4: flat(j.b4) };
}
export type Out = { logits: number[]; size: number; g?: Float32Array };
export function forward(m: Model, x: Float32Array, nrows: number): Out {
  const H = m.H, n = Math.max(1, Math.min(nrows, NROWS));
  const mean = new Float32Array(H), mx = new Float32Array(H).fill(-1e9);
  const h1 = new Float32Array(H), h2 = new Float32Array(H);
  for (let r = 0; r < n; r++) {
    h1.set(m.b1);
    const base = r * RF;
    for (let i = 0; i < RF; i++) { const xv = x[base + i]; if (xv === 0) continue; const o = i * H; for (let j = 0; j < H; j++) h1[j] += xv * m.W1[o + j]; }
    for (let j = 0; j < H; j++) if (h1[j] < 0) h1[j] = 0;
    h2.set(m.b2);
    for (let i = 0; i < H; i++) { const xv = h1[i]; if (xv === 0) continue; const o = i * H; for (let j = 0; j < H; j++) h2[j] += xv * m.W2[o + j]; }
    for (let j = 0; j < H; j++) { const v = h2[j] > 0 ? h2[j] : 0; mean[j] += v / n; if (v > mx[j]) mx[j] = v; }
  }
  const G = 2 * H, g = new Float32Array(G); g.set(m.b3);
  for (let i = 0; i < G; i++) { const xv = i < H ? mean[i] : mx[i - H]; if (xv === 0) continue; const o = i * G; for (let j = 0; j < G; j++) g[j] += xv * m.W3[o + j]; }
  for (let j = 0; j < G; j++) if (g[j] < 0) g[j] = 0;
  const NO = IDEAS.length + 1, out = new Float32Array(NO); out.set(m.b4);
  for (let i = 0; i < G; i++) { const xv = g[i]; if (xv === 0) continue; const o = i * NO; for (let j = 0; j < NO; j++) out[j] += xv * m.W4[o + j]; }
  return { logits: Array.from(out.subarray(0, IDEAS.length)), size: out[IDEAS.length], g };
}
