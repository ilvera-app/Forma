// combo1/lib.ts: LIBRARY of bigger reusable pieces, learned from the TRAIN programs only (Stitch-style frequent subtrees, no hand rules).
// A template = a subtree whose free variables became typed SLOTS ($0,$1,..), bound variables renamed _b0.., literals = the most frequent literals of that shape.
// Learning: every subtree of size MINSZ..MAXSZ of every train program is turned into a shape (literals abstracted); shapes are ranked by
// gain = count * (size - 1) (nodes saved if the shape were one move); greedy: after a pick, occurrences inside picked occurrences are not counted again (compression).
// usage: node lib.ts <outfile.json> [N=120] [MINSZ=4] [MAXSZ=14]   (reads data1/out_final/train_*.prog.jsonl; NEVER test shards)
import { size, tkey, teq } from '../toyworld/core1/core.ts';
import type { E, T } from '../toyworld/core1/core.ts';
import { annotate } from '../toyworld/data1/fast.ts';
import type { Ann } from '../toyworld/data1/fast.ts';
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';

export type Tpl = { id: number; tpl: E; slots: T[]; rt: T; size: number; count: number; gain: number; shape: string; holes: { slot: number; path: number[] }[] };

const isBinderBody = (e: E, c: number): boolean => ((e[0] === 'map' || e[0] === 'filter') && c === 3) || (e[0] === 'fold' && c === 5) || (e[0] === 'let' && c === 3);
// child positions of a node as [childIndex, subExpr] (rec fields are positions 1..n)
export function kids(e: E): [number, E][] {
  switch (e[0]) {
    case 'lit': case 'var': return [];
    case 'list': return e.slice(2).map((x: E, i: number) => [i + 2, x] as [number, E]);
    case 'rec': return (e[1] as [string, E][]).map(([, x], i) => [i + 1, x] as [number, E]);
    case 'get': return [[1, e[1]]];
    case 'let': return [[2, e[2]], [3, e[3]]];
    case 'map': case 'filter': return [[1, e[1]], [3, e[3]]];
    case 'fold': return [[1, e[1]], [2, e[2]], [5, e[5]]];
    case 'lget': return [[1, e[1]], [2, e[2]], [3, e[3]]];
    default: return e.slice(1).map((x: E, i: number) => [i + 1, x] as [number, E]);
  }
}
// canonical form: free vars -> slots, bound vars -> _b0.., literals -> '#' (shape) and kept separately
function canon(e: E, ctx: { [n: string]: T }): { shape: string; tpl: E; slots: T[]; lits: string[] } | null {
  const slots: T[] = [], slotOf = new Map<string, number>(), lits: string[] = []; let nb = 0;
  const go = (x: E, sc: Map<string, string>): E => {
    switch (x[0]) {
      case 'lit': lits.push(JSON.stringify(x[1])); return x;
      case 'var': { const b = sc.get(x[1]); if (b) return ['var', b]; if (!ctx[x[1]]) throw new Error('nov'); let i = slotOf.get(x[1]); if (i === undefined) { i = slots.length; slots.push(ctx[x[1]]); slotOf.set(x[1], i); } return ['var', '$' + i]; }
      case 'let': { const a = go(x[2], sc); const nm = '_b' + nb++; const s2 = new Map(sc); s2.set(x[1], nm); return ['let', nm, a, go(x[3], s2)]; }
      case 'map': case 'filter': { const l = go(x[1], sc); const nm = '_b' + nb++; const s2 = new Map(sc); s2.set(x[2], nm); return [x[0], l, nm, go(x[3], s2)]; }
      case 'fold': { const l = go(x[1], sc), ini = go(x[2], sc); const a = '_b' + nb++, el = '_b' + nb++; const s2 = new Map(sc); s2.set(x[3], a); s2.set(x[4], el); return ['fold', l, ini, a, el, go(x[5], s2)]; }
      case 'list': return ['list', x[1], ...x.slice(2).map((y: E) => go(y, sc))];
      case 'rec': return ['rec', (x[1] as [string, E][]).map(([f, y]) => [f, go(y, sc)])];
      case 'get': return ['get', go(x[1], sc), x[2]];
      default: return [x[0], ...x.slice(1).map((y: E) => go(y, sc))];
    }
  };
  try { const tpl = go(e, new Map()); const sh = JSON.stringify(tpl, (k, v) => v) ; return { shape: shapeOf(tpl, slots), tpl, slots, lits }; } catch { return null; }
}
function shapeOf(t: E, slots: T[]): string {   // literals abstracted
  const go = (x: E): any => x[0] === 'lit' ? ['lit'] : x[0] === 'var' ? x : Array.isArray(x) ? x.map(y => Array.isArray(y) ? go(y) : y) : x;
  return JSON.stringify(go(t)) + '|' + slots.map(tkey).join(',');
}
function withLits(tpl: E, lits: string[]): E {   // put literals (in preorder, same order canon collected them) back
  let i = 0; const go = (x: E): E => x[0] === 'lit' ? ['lit', JSON.parse(lits[i++])] : x[0] === 'var' ? x : Array.isArray(x) ? x.map(y => Array.isArray(y) ? go(y) : y) : x;
  return go(tpl);
}
// holes: slot variables that occur exactly once and not under a binder body (usable as "the unknown child")
export function holesOf(tpl: E, nslots: number): { slot: number; path: number[] }[] {
  const cnt = new Array(nslots).fill(0); const where: (number[] | null)[] = new Array(nslots).fill(null);
  const go = (x: E, path: number[], underBinder: boolean) => {
    if (x[0] === 'var') { const m = /^\$(\d+)$/.exec(x[1]); if (m) { const s = Number(m[1]); cnt[s]++; where[s] = underBinder ? null : path; } return; }
    if (x[0] === 'lit') return;
    for (const [c, y] of kids(x)) go(y, [...path, c], underBinder || isBinderBody(x, c));
  };
  go(tpl, [], false);
  return cnt.map((n, s) => n === 1 && where[s] && where[s]!.length > 0 ? { slot: s, path: where[s]! } : null).filter(Boolean) as any;
}
export function learn(files: string[], N: number, MINSZ: number, MAXSZ: number): Tpl[] {
  type Occ = { pid: number; path: number[]; lits: string[] };
  const byShape = new Map<string, { tpl: E; slots: T[]; rt: T; size: number; occ: Occ[]; litCount: Map<string, number> }>();
  let pid = 0, nprog = 0;
  for (const f of files) for (const l of readFileSync(f, 'utf8').split('\n')) {
    if (!l.trim()) continue; const p = JSON.parse(l); nprog++; pid++;
    const anns: Ann[] = []; try { annotate(p.body, p.params, [], anns); } catch { continue; }
    for (const a of anns) {
      const sz = size(a.e); if (sz < MINSZ || sz > MAXSZ || a.e[0] === 'var' || a.e[0] === 'lit') continue;
      const cx: { [n: string]: T } = Object.fromEntries(a.ctx);
      const c = canon(a.e, cx); if (!c || !c.slots.length && sz < 5) continue;
      let g = byShape.get(c.shape); if (!g) { g = { tpl: c.tpl, slots: c.slots, rt: a.t, size: sz, occ: [], litCount: new Map() }; byShape.set(c.shape, g); }
      g.occ.push({ pid, path: a.path, lits: c.lits }); const lk = c.lits.join('|'); g.litCount.set(lk, (g.litCount.get(lk) ?? 0) + 1);
    }
  }
  // greedy compression: pick the best gain, mark its occurrences covered (pid + path prefix), recount others ignoring occurrences inside covered ones
  const covered = new Map<number, string[]>();   // pid -> list of covered path strings
  const insideCovered = (o: Occ): boolean => { const cv = covered.get(o.pid); if (!cv) return false; const ps = o.path.join('.'); return cv.some(c => ps === c || ps.startsWith(c + '.') || c === ''); };
  const picked: Tpl[] = []; const cands = [...byShape.entries()].filter(([, g]) => g.occ.length >= 3);
  for (let it = 0; it < N; it++) {
    let best: [string, any, number, Occ[]] | null = null;
    for (const [sh, g] of cands) {
      if ((g as any).used) continue;
      const live = covered.size ? g.occ.filter(o => !insideCovered(o)) : g.occ; if (live.length < 3) continue;
      const gain = live.length * (g.size - 1); if (!best || gain > best[2]) best = [sh, g, gain, live];
    }
    if (!best) break; const [sh, g, gain, live] = best; (g as any).used = true;
    for (const o of live) { const a = covered.get(o.pid) ?? []; a.push(o.path.join('.')); covered.set(o.pid, a); }
    let bestLit = ''; let bc = -1; for (const [k, n] of g.litCount) if (n > bc) { bc = n; bestLit = k; }
    const lits = bestLit === '' ? [] : bestLit.split('|');
    const tpl = withLits(g.tpl, lits);
    picked.push({ id: picked.length, tpl, slots: g.slots, rt: g.rt, size: g.size, count: live.length, gain, shape: sh, holes: holesOf(tpl, g.slots.length) });
  }
  void nprog; void teq;
  return picked;
}
if (process.argv[1] && process.argv[1].endsWith('lib.ts')) {
  const [out, N = '120', MIN = '4', MAX = '14'] = process.argv.slice(2);
  const D = 'C:/Users/ilver/Desktop/AI/toyworld/data1/out_final/';
  const files = readdirSync(D).filter(f => /^train_\d+\.prog\.jsonl$/.test(f)).map(f => D + f);   // TRAIN shards only
  const t0 = Date.now(); const lib = learn(files, Number(N), Number(MIN), Number(MAX));
  writeFileSync(out, JSON.stringify({ trainFiles: files.length, N: Number(N), MIN: Number(MIN), MAX: Number(MAX), lib }, null, 0));
  console.log('library', lib.length, 'templates from', files.length, 'train shards in', ((Date.now() - t0) / 1000).toFixed(0) + 's');
  for (const t of lib.slice(0, 25)) console.log(t.id, 'size', t.size, 'count', t.count, 'gain', t.gain, 'holes', t.holes.length, JSON.stringify(t.tpl).slice(0, 150));
}
