// real1/read.ts: READ one real function as a BLACK BOX. Input: parameter types (from the declared signature) and the right to call it.
// Output: a wish = recorded behaviour (cases), the return kind seen, and "constants found from behaviour" (change points,
// periods, output values). It never looks at the function text, the lifted object or the constants of the code.
import { writeFileSync, mkdirSync } from 'node:fs';
import { rng, randNum, NUMLIT } from './tw/core1/core.ts';
import { numBoundary } from './tw/edge1/edgegen.ts';
import { loadRows, original, bits, HERE } from './lib.ts';
import type { Row } from './lib.ts';

const dv = new DataView(new ArrayBuffer(8));
const ord = (x: number): bigint => { dv.setFloat64(0, x); const b = dv.getBigInt64(0); return b < 0n ? -(b & 0x7fffffffffffffffn) : b; };
const unord = (o: bigint): number => { dv.setBigInt64(0, o < 0n ? ((-o) | (1n << 63n)) - (1n << 64n) : o); return dv.getFloat64(0); };

export type Wish = {
  format: 'real1-wish/1'; id: number; params: { name: string; type: string }[]; ret: 'num' | 'bool' | null; queries: number;
  consts: number[]; notes: string[]; cant: string | null; cases: { in: string[]; out: string }[];
};
const ser = (v: any): string => typeof v === 'number' ? (Object.is(v, -0) ? '-0' : String(v)) : typeof v === 'boolean' ? (v ? 'T' : 'F') : 'X:' + typeof v;

export function readFn(row: Row): { wish: Wish; oracle: ((a: number[]) => any) | null } {
  const wish: Wish = { format: 'real1-wish/1', id: row.id, params: [], ret: null, queries: 0, consts: [], notes: [], cant: null, cases: [] };
  // 1. parameter types from the declared signature
  for (let i = 0; i < row.sig.length; i++) {
    const t = row.sig[i];
    if (t !== 'number' && t !== 'boolean') { wish.cant = 'READ: parameter type ' + t + ' not in the readable kinds'; return { wish, oracle: null }; }
    wish.params.push({ name: 'p' + i, type: t === 'number' ? 'num' : 'bool' });
  }
  let f: (...a: any[]) => any;
  try { f = original(row.src); } catch (e: any) { wish.cant = 'READ: cannot run the original (' + e.message + ')'; return { wish, oracle: null }; }
  const np = wish.params.length; const isB = wish.params.map(p => p.type === 'bool');
  let err = 0;
  const oracle = (a: number[]) => { wish.queries++; try { return f(...a); } catch { err++; return { __err: 1 }; } };
  const R = rng(row.id * 7919 + 13);
  const rnd = (j: number) => isB[j] ? R.r() < 0.5 : (R.r() < 0.25 ? R.int(1500) - 100 : randNum(R));
  const record = (a: any[]) => { const o = oracle(a); wish.cases.push({ in: a.map((v, j) => isB[j] ? (v ? '1' : '0') : bits(v)), out: ser(o) === 'X:object' ? 'ERR' : (typeof o === 'number' ? (Number.isNaN(o) ? 'NaN' : bits(o)) : typeof o === 'boolean' ? (o ? 't' : 'f') : 'X:' + typeof o) }); return o; };
  // 2. random probes + type-order boundary values of the type (numbers: NaN -0 0 inf +-1 +-0.5 ...)
  const kinds = new Set<string>();
  const nb = numBoundary([]);
  for (let i = 0; i < 300; i++) { const o = record(Array.from({ length: np }, (_, j) => rnd(j))); kinds.add(o && (o as any).__err ? 'throw' : typeof o); }
  for (let i = 0; i < 150; i++) { const o = record(Array.from({ length: np }, (_, j) => isB[j] ? R.r() < 0.5 : nb[R.int(nb.length)])); kinds.add(o && (o as any).__err ? 'throw' : typeof o); }
  kinds.delete('throw');
  if (err > 0) wish.notes.push('original threw on ' + err + ' probes');
  if (kinds.size !== 1 || !(kinds.has('number') || kinds.has('boolean'))) { wish.cant = 'READ: output kinds seen: ' + [...kinds].join(',') + ' (not a single number/boolean kind)'; return { wish, oracle }; }
  wish.ret = kinds.has('number') ? 'num' : 'bool';
  if (err > 0) { wish.cant = 'READ: the original throws on some inputs (errors are not in this core)'; return { wish, oracle }; }
  // 3. constants from behaviour
  const found = new Set<number>(), lowp = new Set<number>(); let low = false; const add = (x: number) => { if (Number.isFinite(x)) (low ? lowp : found).add(Object.is(x, -0) ? 0 : x); };
  const BV = [0, 1, 2, 5, 10, 12, 24, 30, 59, 60, 100, -1, 0.5, 1000, 2024];
  const numIdx = wish.params.map((p, j) => p.type === 'num' ? j : -1).filter(j => j >= 0);
  const GRID: number[] = (() => { const g = new Set<number>(); for (let k = -30; k <= 62; k++) { g.add(2 ** k); g.add(-(2 ** k)); } for (let e = -300; e <= 300; e += 4) { g.add(10 ** e); g.add(-(10 ** e)); } for (const e of [3, 6, 9, 12, 15]) for (const m of [1, 2, 5]) { g.add(m * 10 ** e); g.add(-m * 10 ** e); } g.add(0); return [...g].sort((a, b) => a - b); })();
  for (const j of numIdx) {
    for (let b = 0; b < (np === 1 ? 1 : 10); b++) {
      const base = Array.from({ length: np }, (_, q) => isB[q] ? R.r() < 0.5 : (b === 0 ? 0 : b === 1 ? 1 : BV[R.int(BV.length)]));
      const line = (x: number) => { const a = base.slice(); a[j] = x; return a; };
      const at = (x: number) => ser(oracle(line(x)));
      // integer scan
      const LO = -64, HI = 1700; const seq: string[] = []; for (let x = LO; x <= HI; x++) seq.push(at(x));
      let changes = 0; for (let i = 1; i < seq.length; i++) if (seq[i] !== seq[i - 1]) changes++;
      if (changes <= 0.3 * seq.length) { for (let i = 1; i < seq.length && found.size < 400; i++) if (seq[i] !== seq[i - 1]) { add(LO + i - 1); add(LO + i); } }
      else {
        // many changes: look for a period p, then for the places where the period breaks (nested rules like %4, %100, %400)
        let per = 0;
        for (let p = 2; p <= 400 && !per; p++) { let bad = 0, n = 0; for (let i = p; i < seq.length; i++) { n++; if (seq[i] !== seq[i - p]) bad++; } if (bad <= 0.05 * n && bad < n) per = p; }
        if (per) {
          add(per); const dev: number[] = []; for (let i = per; i < seq.length; i++) if (seq[i] !== seq[i - per] && LO + i > 0) dev.push(LO + i);
          if (dev.length) { const d0 = dev[0]; add(d0); const ds = new Set(dev); for (let m = 2; m <= 12 && m * d0 <= HI; m++) if (!ds.has(m * d0)) add(m * d0); }
        }
      }
      // wide scan (powers of two and ten): where the answer changes, bisect to the adjacent doubles
      let prev = at(GRID[0]), nf = 0, dense = false; const fl: [number, number][] = [];
      for (let i = 1; i < GRID.length; i++) { const cur = at(GRID[i]); if (cur !== prev) { fl.push([GRID[i - 1], GRID[i]]); if (fl.length > 8) { dense = true; break; } } prev = cur; }
      if (!dense) for (const [lo0, hi0] of fl) {
        const flo = at(lo0); let a = ord(lo0), z = ord(hi0);
        for (let i = 0; i < 70 && z - a > 1n; i++) { const m = (a + z) / 2n; if (at(unord(m)) === flo) a = m; else z = m; }
        const lo = unord(a), hi = unord(z); add(lo); add(hi); add(Math.round(lo)); add(Math.round(hi)); nf++;
      }
      low = true; // output values themselves (and their reciprocals) at a few points
      for (const x of [-1, 0, 1, 2, 10]) { const o = oracle(line(x)); if (typeof o === 'number' && Number.isFinite(o)) { add(o); if (o !== 0) add(1 / o); add(Math.abs(o)); } }
      const o0 = oracle(line(0)), o1 = oracle(line(1)); if (typeof o0 === 'number' && typeof o1 === 'number') { add(o1 - o0); if (o1 - o0 !== 0) add(1 / (o1 - o0)); }
      low = false;
    }
  }
  const base = new Set(NUMLIT.map(String));
  const srt = (a: number, b: number) => (Number.isInteger(a) ? 0 : 1) - (Number.isInteger(b) ? 0 : 1) || Math.abs(a) - Math.abs(b) || a - b;
  const list = [...[...found].filter(x => !base.has(String(x))).sort(srt), ...[...lowp].filter(x => !base.has(String(x)) && !found.has(x)).sort(srt)]; const _unused = [].sort((a, b) => (Number.isInteger(a) ? 0 : 1) - (Number.isInteger(b) ? 0 : 1) || Math.abs(a) - Math.abs(b) || a - b);
  wish.consts = list.slice(0, 40);
  if (list.length > 40) wish.notes.push('constants found: ' + list.length + ', kept 40');
  // 4. record the scan questions too (the wish is everything READ asked)
  return { wish, oracle };
}

if (process.argv[1]?.endsWith('read.ts')) {
  mkdirSync(HERE + '/wish', { recursive: true });
  const rows = loadRows().filter(r => r.obj);
  const t0 = Date.now(); let cant = 0;
  for (const r of rows) {
    const t = Date.now(); const { wish } = readFn(r); if (wish.cant) cant++;
    writeFileSync(HERE + `/wish/f${r.id}.json`, JSON.stringify(wish));
    if (r.id % 20 === 0) console.log('read', r.id, 'ret', wish.ret, 'consts', wish.consts.slice(0, 8).join(','), 'queries', wish.queries, (Date.now() - t) + 'ms');
  }
  console.log('READ done', rows.length, 'functions; cant', cant, 'ms', Date.now() - t0);
}
