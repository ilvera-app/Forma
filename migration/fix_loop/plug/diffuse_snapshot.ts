// diffuse1/diffuse.ts: SKETCH + REVIEW ROUNDS instead of top-first search.
// Reuses split1's Gen (picker, bank, split rules, kernel checks) as is; only the search order changes.
//  - Sketch: a whole tree at once. Every node = (its spec = a wish derived by the split rules, a move or a HOLE). Drafted greedily from the picker (first move whose kernel check passes),
//    all branches to full depth, NO backtracking: a branch that finds no move becomes a HOLE and the draft goes on with its siblings.
//  - Review: every node run against its own spec (a finished subtree whose real run fails its spec = BAD); blame(n) = sum over open items (holes, bad nodes) below n of cost * DECAY^distance.
//    Cost of an open item = predicted size of its wish (picker's size head). Holes with "no legal move" cost 1.5x (suspect spec).
//  - Fix: re-propose the worst nodes (ANY depth, the root too; nothing locked) from the picker's top-k (k grows with the number of tries at that node), re-derive the children's specs, draft the new subtree,
//    keep it only if the open cost under that node goes DOWN, else revert (and never try that move there again).
//  - Stall kick (KICK=1): after STALL fix tries without a gain, force one re-proposal at a shallow node even if it is worse (noise step), tabu stops loops.
// Final answer is the same as top-first's: a complete tree whose children compose exactly (every move kernel-checked) and which meets all rows.
import { evalA, same, show, size } from '../core1/core.ts';
import type { E, Env } from '../core1/core.ts';
import { appendFileSync } from 'node:fs';
import { meets } from '../core1/split.ts';
import type { Wish } from '../split1/enc.ts';
import { FastGen } from './fastgen.ts';
import type { Model } from '../split1/model.ts';

type Move = ReturnType<FastGen['movesFor']>[number];
export class N {
  w!: Wish; key = ''; depth = 0; anc: string[] = []; parent: N | null = null;
  kind: 'leaf' | 'move' | 'hole' = 'hole'; e?: E; m?: Move; sig = ''; kids: N[] = []; why = '';
  done = false; bad = false; expr?: E; bud = 99;
}
const DECAY = Number(process.env.DECAY ?? 0.7), KFIX = Number(process.env.KFIX ?? 3), STALL = Number(process.env.STALL ?? 8), KICK = (process.env.KICK ?? '1') === '1';
const MARGIN = Number(process.env.MARGIN ?? 0.5);
const BUDK = Number(process.env.BUDK ?? 2), BUDC = Number(process.env.BUDC ?? 4);
const RESTART = (process.env.RESTART ?? '1') === '1';
const KDRAFT = Number(process.env.KDRAFT ?? 2);
export class Diff extends FastGen {
  info: any = {}; hist: string[] = [];
  mcache = new Map<string, { k: number; list: Move[] }>(); failSig = new Map<string, Set<string>>(); tabu = new Map<string, Set<string>>(); att = new Map<string, number>(); exh = new Set<string>(); hc = new Map<string, number>();
  root!: N;
  constructor(m: Model) { super(m); }
  out(): boolean { if (this.checks >= this.budget) { this.cant ??= 'out of checks'; return true; } if (Date.now() > this.deadline) { this.cant ??= 'out of time'; return true; } return false; }
  sigOf(m: Move): string { return m.idea + JSON.stringify(m.e) + '~' + m.kids.map(k => this.key(k.w)).join('~'); }
  cands(idea: string, w: Wish, cc: any): any[] {
    const t = Date.now(); const r = super.cands(idea, w, cc); const d = Date.now() - t;
    if (d > 3000) { try { appendFileSync('C:/Users/ilver/Desktop/AI/toyworld/diffuse1/results/slow.log', idea + ' ' + d + 'ms rt=' + JSON.stringify(w.rt) + ' rows=' + w.envs.length + ' ' + this.key(w).slice(0, 400) + String.fromCharCode(10)); } catch { } }
    return r;
  }
  mlist(w: Wish, key: string, k: number): Move[] {
    const c = this.mcache.get(key); if (c && c.k >= k) return c.list;
    const list = this.movesFor(w, k); this.mcache.set(key, { k, list }); return list;
  }
  holeCost(n: N): number { let c = this.hc.get(n.key); if (c === undefined) { c = Math.max(1, this.predSize(n.w)); this.hc.set(n.key, c); } return n.why === 'no legal move' ? c * 1.5 : c; }
  // ---- sketch ----
  mk(w: Wish, depth: number, anc: string[], parent: N | null): N { const n = new N(); n.w = w; n.key = this.key(w); n.depth = depth; n.anc = [...anc, n.key]; n.parent = parent; return n; }
  draft(w: Wish, depth: number, anc: string[], parent: N | null, pbud = 1e9): N {
    this.maxDepth = Math.max(this.maxDepth, depth);
    const n = this.mk(w, depth, anc, parent);
    const hit = this.memoOk.get(n.key); if (hit) { n.kind = 'leaf'; n.e = hit; n.done = true; n.expr = hit; return n; }
    const l = this.leaf(w); if (l) { n.kind = 'leaf'; n.e = l; n.done = true; n.expr = l; this.memoOk.set(n.key, l); return n; }
    if (depth > 20) { n.why = 'too deep'; return n; }
    n.bud = Math.min(pbud - 1, Math.ceil(BUDK * this.predSize(w)) + BUDC);
    if (n.bud < 1) { n.why = 'size budget'; return n; }
    if (this.out()) { n.why = 'out of budget'; return n; }
    this.path.add(n.key);
    try {
      const list = this.mlist(w, n.key, depth === 0 ? Math.min(14, KDRAFT + 2 * this.restarts) : KDRAFT);
      const fs = this.failSig.get(n.key) ?? new Set<string>();
      for (const m of list) {
        const s = this.sigOf(m); if (fs.has(s) || (depth === 0 && this.rootTabu.has(s))) continue;
        if (this.out()) { n.why = 'out of budget'; return n; }
        this.checks += Math.max(1, m.kids.length); this.moves++;
        if (!m.check()) { fs.add(s); this.failSig.set(n.key, fs); continue; }
        this.expand(n, m, s); return n;
      }
      n.why = 'no legal move'; return n;
    } finally { this.path.delete(n.key); }
  }
  expand(n: N, m: Move, s: string) {   // n.path must be set by the caller (this.path includes n.key and its ancestors)
    n.kind = 'move'; n.m = m; n.sig = s; n.why = '';
    n.kids = m.kids.map(kd => this.draft(kd.w, n.depth + 1, n.anc, n, n.bud)); n.kids.forEach(k => k.parent = n);
    this.finish(n);
  }
  asm(n: N): E {
    if (n.kind === 'hole') return ['var', n.why === 'no legal move' ? '?!' : '?'];
    if (n.kind === 'leaf') return n.e!;
    const e: E = JSON.parse(JSON.stringify(n.m!.e));
    n.m!.kids.forEach((kd, i) => { const s = this.asm(n.kids[i]); if (e[0] === 'rec') e[1][kd.c - 1][1] = s; else e[kd.c] = s; });
    return e;
  }
  specOk(n: N, e: E): boolean {
    try { for (let q = 0; q < n.w.envs.length; q++) if (!meets(n.w.entries[q], evalA(e, n.w.envs[q] as Env))) return false; return true; } catch { return false; }
  }
  finish(n: N) {   // recompute done / bad from the kids; REVIEW of this node: run it against its own spec
    n.done = false; n.bad = false; n.expr = undefined;
    if (n.kind === 'leaf') { n.done = true; return; }
    if (n.kind === 'hole') return;
    if (!n.kids.every(k => k.done)) return;
    const e = this.asm(n);
    if (this.specOk(n, e)) { n.done = true; n.expr = e; this.memoOk.set(n.key, e); } else { n.bad = true; this.nBad++; }
  }
  nBad = 0; restarts = 0; rootTabu = new Set<string>();
  // ---- review ----
  open(n: N, acc: N[] = []): N[] { if (n.kind === 'hole') acc.push(n); else if (n.kind === 'move') { if (n.bad && n.kids.every(k => k.done)) acc.push(n); else n.kids.forEach(k => this.open(k, acc)); } return acc; }
  nHoles(n: N): number { return this.open(n).length; }
  S(n: N): number { const e = this.asm(n); return size(e) - this.nHoles(n) + this.H(n); }   // estimated final size: nodes placed + predicted size of every open item
  H(n: N): number { return this.open(n).reduce((s, o) => s + this.holeCost(o), 0); }
  nodes(n: N, acc: N[] = []): N[] { acc.push(n); n.kids.forEach(k => this.nodes(k, acc)); return acc; }
  blame(root: N): Map<N, number> {
    const B = new Map<N, number>();
    const go = (n: N): number => {
      let b = 0;
      if (n.kind === 'hole' || (n.bad && n.kids.every(k => k.done))) b += this.holeCost(n);
      for (const k of n.kids) b += DECAY * go(k);
      B.set(n, b); return b;
    };
    go(root); return B;
  }
  snap(note: string) { if (this.hist.length < 30) this.hist.push(note + ' | S=' + this.S(this.root).toFixed(1) + ' open=' + this.H(this.root).toFixed(1) + ' | ' + show(this.asm(this.root)).slice(0, 900)); }
  // ---- fix ----
  replace(n: N, nn: N) {   // put nn's content into node n (keeps parent links), then refresh the ancestors
    n.kind = nn.kind; n.e = nn.e; n.m = nn.m; n.sig = nn.sig; n.kids = nn.kids; n.why = nn.why; n.done = nn.done; n.bad = nn.bad; n.expr = nn.expr;
    n.kids.forEach(k => k.parent = n);
    for (let p = n.parent; p; p = p.parent) this.finish(p);
  }
  snapState(n: N) { return { kind: n.kind, e: n.e, m: n.m, sig: n.sig, kids: n.kids, why: n.why, done: n.done, bad: n.bad, expr: n.expr }; }
  fixNode(n: N, force: boolean): boolean {
    const key = n.key; const a = (this.att.get(key) ?? 0) + 1; this.att.set(key, a);
    const kalt = Math.min(14, KFIX + 2 * a);
    this.path = new Set(n.anc);
    let list: Move[]; try { list = this.mlist(n.w, key, kalt); } catch { list = []; }
    const tb = this.tabu.get(key) ?? new Set<string>(); this.tabu.set(key, tb);
    const fs = this.failSig.get(key) ?? new Set<string>(); this.failSig.set(key, fs);
    let prop: Move | null = null, ps = '';
    for (const m of list) {
      const s = this.sigOf(m); if (s === n.sig || tb.has(s) || fs.has(s)) continue;
      if (this.out()) return false;
      this.checks += Math.max(1, m.kids.length); this.moves++;
      if (!m.check()) { fs.add(s); continue; }
      prop = m; ps = s; break;
    }
    if (!prop) { if (kalt >= 14 || list.length < kalt) this.exh.add(key); return false; }
    tb.add(ps);
    const hOld = this.S(n), old = this.snapState(n), oldDepthNote = n.depth;
    const nn = this.mk(n.w, n.depth, n.anc.slice(0, -1), n.parent); this.path = new Set(n.anc); nn.bud = n.bud;
    this.expand(nn, prop, ps);
    const hNew = this.S(nn);
    this.info.tries++;
    if (hNew < hOld - MARGIN || force) {
      const oldIdea = old.kind === 'move' ? old.m!.idea : old.kind === 'hole' ? 'HOLE' : 'leaf';
      this.replace(n, nn); this.info.accepted++; if (oldDepthNote <= 1) this.info.highFix++; this.info.maxFixDepth = Math.max(this.info.maxFixDepth, oldDepthNote);
      this.snap(`fix d${oldDepthNote} ${oldIdea}->${prop.idea} (open ${hOld.toFixed(1)}->${hNew.toFixed(1)}${force ? ' KICK' : ''})`);
      return true;
    }
    return false;
  }
  pick(root: N, B: Map<N, number>): N | null {
    const cand = this.nodes(root).filter(n => (B.get(n) ?? 0) > 0 && n.kind !== 'leaf' && !(n.kind === 'hole' && n.why !== 'no legal move') && !this.exh.has(n.key));
    if (!cand.length) return null;
    const w = (n: N) => (B.get(n) ?? 0) / Math.pow(1 + (this.att.get(n.key) ?? 0), 1.5);
    if (Math.random() < 0.6) { let best = cand[0]; for (const n of cand) if (w(n) > w(best)) best = n; return best; }
    const tot = cand.reduce((s, n) => s + w(n), 0); let r = Math.random() * tot; for (const n of cand) { r -= w(n); if (r <= 0) return n; } return cand[cand.length - 1];
  }
  build(rootW: Wish, _ks: number[], budget: number, ms: number): { e: E | null; k: number } {
    this.reset(budget, ms); this.mcache.clear(); this.failSig.clear(); this.tabu.clear(); this.att.clear(); this.exh.clear(); this.hc.clear(); this.hist = []; this.nBad = 0; this.restarts = 0; this.rootTabu = new Set();
    this.info = { tries: 0, accepted: 0, highFix: 0, maxFixDepth: 0, rounds: 0, kicks: 0, h0: 0, hEnd: 0, nodes0: 0, open0: 0, draftMs: 0, bad: 0 };
    this.path = new Set(); const t0 = Date.now();
    this.root = this.draft(rootW, 0, [], null, 1e9);
    this.info.draftMs = Date.now() - t0; this.info.h0 = this.S(this.root); this.info.open0 = this.open(this.root).length; this.info.nodes0 = this.nodes(this.root).length;
    this.snap('draft');
    let sinceGain = 0;
    while (!this.root.done) {
      if (this.out()) break;
      this.info.rounds++;
      let progressed = false, stuck = false;
      for (let f = 0; f < KFIX && !this.root.done; f++) {
        if (this.out()) break;
        const B = this.blame(this.root); const n = this.pick(this.root, B);
        if (!n) { stuck = true; break; }
        if (this.fixNode(n, false)) { progressed = true; sinceGain = 0; } else sinceGain++;
      }
      if (this.root.done) break;
      if (!progressed && sinceGain >= STALL && KICK && !this.out()) {
        // noise step: re-propose a shallow node that has open items below it, even if worse
        const B = this.blame(this.root); const cand = this.nodes(this.root).filter(n => n.kind === 'move' && (B.get(n) ?? 0) > 0 && !this.exh.has(n.key));
        if (cand.length) { const n = cand[Math.floor(Math.random() * Math.min(cand.length, 1 + Math.floor(cand.length / 2)))]; if (this.fixNode(n, true)) { this.info.kicks++; sinceGain = 0; } }
        else sinceGain = 0;
      }
      if (stuck && RESTART && this.restarts < 12 && this.root.kind === 'move') {   // all nodes exhausted: start a NEW sketch from another root move (population of sketches, one after the other)
        this.rootTabu.add(this.root.sig); this.restarts++; this.info.restarts = this.restarts; this.att.clear(); this.exh.clear(); this.path = new Set();
        this.root = this.draft(rootW, 0, [], null, 1e9); this.snap('restart ' + this.restarts); sinceGain = 0; continue;
      }
      if (stuck) { this.cant ??= 'no legal move'; break; }
    }
    this.info.hEnd = this.S(this.root); this.info.bad = this.nBad;
    if (this.root.done) { this.snap('final'); return { e: this.root.expr!, k: 1 }; }
    this.cant ??= 'no legal move';
    return { e: null, k: 1 };
  }
}
void same; void size;
