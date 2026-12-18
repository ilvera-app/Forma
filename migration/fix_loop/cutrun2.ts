// combo1/run.ts: ONE runner for every combination. Standard row per program: built / right / WRONG / can't + reason / checks / ms.
// usage: node run.ts <config> <bench> <shard> <nshards> [perSet=40] [tag]
//   config = name of configs/<name>.json (or a path). bench = b1 (3-11) | b2 (12-25) | b3 (26-40) | b4 (41-60) (files bench/<bench>.json, fixed lists, 40 programs each).
//   env: ONLY=<name> run one program; MS / BUDGET override the config.
// Same outer loop and SAME judge as scale1/run.ts (WRONG = built but not equal to the hidden program on 2,000 fresh random inputs + the judge edge set).
// The questions part (config "questions") only changes what the builder may ASK the old code after its pool agrees:
//   q3 = scale1 (edge set q1 + 4,000 random, 3 counter-examples per round)   fix2 = + core1_fix2 candidate-literal / flip questions (q4)
//   edge = + edge1 type-order boundary questions (read from toyworld/edge1/edgegen.ts)   fix2+edge = both.
import { runA, compileB, same, show, size, rng, randArgs, toJ, ser } from '../toyworld/core1/core.ts';
import type { Prog, V, E } from '../toyworld/core1/core.ts';
import { envOf } from '../toyworld/core1_fix/hidden.ts';
import { q1Edges } from '../toyworld/core1_fix/edges_q1.ts';
import { judgeEdges } from '../toyworld/core1_fix/edges_judge.ts';
import { q4Questions } from '../toyworld/core1_fix2/q45.ts';
import { judge3Edges } from '../toyworld/core1_fix2/judge3.ts';
import type { Entry } from '../toyworld/core1/split.ts';
import { Gen, CFG } from './gen.ts';
import { Diff } from './sketch.ts';
import { relevance } from './relev.ts';
import { inlineLets, regionTree, resetBoxIds, allBoxes } from '../toyworld/cut1/cut.ts';
import { buildBoxesRel } from './cutbox.ts';
import { loadModel } from './model.ts';
import { learn } from './lib.ts';
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';

const HERE = 'C:/Users/ilver/Desktop/AI/fix_loop/';
const [, , CONF = 'base', BENCH = 'b1', SH = '0', NSH = '1', PERS = '40', TAGX = ''] = process.argv;
const SHARD = Number(SH), NS = Number(NSH);
const conf = JSON.parse(readFileSync(existsSync(CONF) ? CONF : HERE + 'configs/' + CONF + '.json', 'utf8'));
const NAME: string = conf.name ?? CONF;
const MS = Number(process.env.MS ?? conf.ms ?? 20000), BUDGET = Number(process.env.BUDGET ?? conf.budget ?? 1500), ROUNDS = 10, NPOOL = 4000, NFRESH = 2000;
const KS: number[] = conf.ks ?? [1, 2, 4];
const QUES: string = conf.questions ?? 'q3';
// ---- switches ----
CFG.draft = conf.draft ?? 'top';
CFG.reviewRounds = conf.review?.rounds ?? 0; CFG.reviewFix = conf.review?.fix ?? 3;
CFG.bu = !!conf.bottomup; CFG.cache = !!conf.cache;
CFG.value = conf.value ?? 'off'; CFG.valueFile = conf.valueFile ? (existsSync(conf.valueFile) ? conf.valueFile : HERE + conf.valueFile) : HERE + 'plug/value1.json';
CFG.libPos = conf.library?.pos ?? 1;
if (conf.library?.on) {
  const f = conf.library.file ? HERE + conf.library.file : HERE + 'plug/lib' + (conf.library.n ?? 120) + '.json';
  if (!existsSync(f)) throw new Error('library file missing: ' + f + ' (node lib.ts ' + f + ' N)');
  CFG.lib = JSON.parse(readFileSync(f, 'utf8')).lib.slice(0, conf.library.n ?? 1000);
}
void learn;
const model = loadModel(conf.model ?? 'C:/Users/ilver/Desktop/AI/toyworld/scale1/out/model_W2D3.json');
const gen: any = CFG.draft === 'sketch' ? new Diff(model) : new Gen(model);
let edgeQ: any = null;
if (QUES.includes('edge')) edgeQ = (await import('../toyworld/edge1/edgegen.ts')).edgeQuestions;

type Item = { name: string; size: number; params: any; ret: any; body: E; seed: number };
let items: Item[] = JSON.parse(readFileSync(HERE + 'bench/' + BENCH + '.json', 'utf8')).slice(0, Number(PERS));
if (process.env.QUICK === '1') items = items.filter((_, i) => i % 4 === 0);   // QUICK: fixed 10 of the 40 (every 4th)
const bucketOf = (s: number) => s <= 11 ? '3-11' : s <= 25 ? '12-25' : s <= 40 ? '26-40' : '41-60';

function judge(pr: Prog, built: E, sets: { name: string; ins: V[][]; outs: V[] }[], exIns: V[][], exOuts: V[]) {
  const cand: Prog = { params: pr.params, ret: pr.ret, body: built };
  const g = compileB(cand); let wrongWish = false;
  exIns.forEach((a, i) => { if (!same(runA(cand, a), exOuts[i]) || !same(g(...a), exOuts[i])) wrongWish = true; });
  for (const s of sets) for (let i = 0; i < s.ins.length; i++) {
    let o: V; try { o = runA(cand, s.ins[i]); } catch { return { lost: true, where: s.name, wrongWish, firstDiff: 'threw' }; }
    if (!same(o, s.outs[i])) return { lost: true, where: s.name, wrongWish, firstDiff: JSON.stringify(s.ins[i].map(toJ)) + ' want ' + JSON.stringify(toJ(s.outs[i])) + ' got ' + JSON.stringify(toJ(o)) };
  }
  return { lost: false, wrongWish };
}
const maxList = (v: V): number => Array.isArray(v) ? Math.max(v.length, ...v.map(maxList)) : (v && typeof v === 'object') ? Math.max(0, ...Object.values(v).map(x => maxList(x as V))) : 0;
const isLong = (a: V[]) => a.map(ser).join('').length > 150 || a.some(v => maxList(v) > 12);

const lines: string[] = []; const T00 = Date.now();
items.forEach((h, hi) => {
  if (hi % NS !== SHARD) return;
  if (process.env.ONLY && h.name !== process.env.ONLY) return;
  const pr: Prog = { params: h.params, ret: h.ret, body: h.body };
  const oracle = (a: V[]) => runA(pr, a);
  const t0 = Date.now(), cpu0 = process.cpuUsage();
  const q1 = q1Edges(pr); const Rp = rng(h.seed + 6); const rpool: V[][] = []; for (let i = 0; i < NPOOL; i++) rpool.push(randArgs(pr, Rp));
  const pool = [...q1, ...rpool]; const poolOut = pool.map(oracle);
  const Rq = rng(h.seed + 5), Rq4 = rng(h.seed + 9);
  const rows: V[][] = []; const nq = Math.min(12, q1.length); for (let i = 0; i < nq; i++) rows.push(q1[Math.floor(i * q1.length / nq)]); while (rows.length < 16) rows.push(randArgs(pr, Rq));
  let outs = rows.map(oracle);
  let checks = 0, looks = 0, round = 0, built: E | null = null, cant: string | null = null, kUsed = 0, ownFail = false, maxDepth = 0, extraQ = 0, qHit = 0;
  const run = { reviewTries: 0 };
  let relInfo: any = null; let tree: any = null; const bstat = { inputs: 0, kept: 0, boxes: 0, foreign: 0 };
  if (false) { const probe = [...q1, ...rpool.slice(0, 200)].map(a => envOf(pr, a)); relInfo = relevance(pr.params.map(([n, t]: any) => [n, t] as [string, any]), probe, env => oracle(pr.params.map(([n]: any) => env[n]))); }
  for (round = 0; round < ROUNDS; round++) {
    const wish = { ctx: pr.params.filter(([n]: any) => true).map(([n, t]: any) => [n, t] as [string, any]), rt: pr.ret, envs: rows.map(a => envOf(pr, a)), entries: outs.map(v => ({ k: 'eq', v } as Entry)) };
    if (!tree) { resetBoxIds(); const ib = inlineLets(pr.body); const ctxT: any = {}; pr.params.forEach(([n, t]: any) => ctxT[n] = t); tree = regionTree(ib, Number(process.env.RS ?? 6), ctxT); }
    const probeEnvs = [...q1, ...rpool.slice(0, 120)].map(a => envOf(pr, a));
    const cr = buildBoxesRel(gen, pr.params as any, tree, rows.map(a => envOf(pr, a)), probeEnvs, KS, BUDGET - checks, MS, !!conf.relev, bstat); const r: any = { e: cr.e, k: cr.k }; gen.cant = cr.cant; gen.checks = cr.checks; gen.looks = cr.looks; gen.maxDepth = cr.maxDepth; checks += gen.checks; looks += gen.looks; maxDepth = Math.max(maxDepth, gen.maxDepth);
    if (!r.e) { cant = gen.cant ?? 'no way found'; built = null; break; }
    built = r.e; kUsed = r.k;
    const cand: Prog = { params: pr.params, ret: pr.ret, body: built };
    const g = compileB(cand);
    rows.forEach((a, i) => { if (!same(runA(cand, a), outs[i]) || !same(g(...a), outs[i])) ownFail = true; });
    const cex: [V[], V][] = [];
    for (let i = 0; i < pool.length && cex.length < 3; i++) { let o: V; try { o = runA(cand, pool[i]); } catch { o = '<threw>'; } if (!same(o, poolOut[i])) cex.push([pool[i], poolOut[i]]); }
    const askMore = (qs: V[][]) => { for (const a of qs) { if (cex.length >= 3) break; if (isLong(a)) continue; extraQ++; let w: V; try { w = oracle(a); } catch { continue; } let o: V; try { o = runA(cand, a); } catch { o = '<threw>'; } if (!same(o, w)) { cex.push([a, w]); qHit++; } } };
    if (!cex.length && QUES.includes('fix2')) { try { askMore(q4Questions(pr, built, Rq4)); } catch { } }
    if (!cex.length && edgeQ) { try { askMore(edgeQ(pr, [pr.body, built], Rq)); } catch { } }
    if (!cex.length) break;
    if (round === ROUNDS - 1) { cant = 'too many rounds'; built = null; break; }
    for (const [a, w] of cex) { rows.push(a); outs = [...outs, w]; }
  }
  const row: any = { cfg: NAME, bench: BENCH, i: hi, name: h.name, bucket: bucketOf(h.size), size: h.size, hidden: show(pr.body).slice(0, 300), built: !!built, cant, ownFail, checks, looks, rounds: round + 1, k: kUsed, maxDepth, ms: Date.now() - t0, cpuMs: Math.round((process.cpuUsage(cpu0).user + process.cpuUsage(cpu0).system) / 1000), rows: rows.length, extraQ, qHit, nParams: pr.params.length, bstat, nBoxes: tree ? allBoxes(tree).length : 0, nKept: relInfo ? relInfo.keep.length : pr.params.length };
  row.reviewK = gen.reviewK ?? 0; row.libSolved = gen.cnt?.libSolved ?? 0; row.bankSolved = gen.cnt?.bankSolved ?? 0;
  if (CFG.draft === 'sketch' && gen.info) row.sketch = { tries: gen.info.tries, accepted: gen.info.accepted, highFix: gen.info.highFix, rounds: gen.info.rounds, h0: gen.info.h0, hEnd: gen.info.hEnd };
  if (built) {
    const Rf = rng(h.seed + 1); const fresh: V[][] = []; for (let i = 0; i < NFRESH; i++) fresh.push(randArgs(pr, Rf));
    const jE = judgeEdges(pr);
    const j = judge(pr, built, [{ name: 'random', ins: fresh, outs: fresh.map(oracle) }, { name: 'edge', ins: jE, outs: jE.map(oracle) }], rows, outs);
    row.right = !j.lost; row.where = j.where; row.wrongWish = j.wrongWish; row.firstDiff = j.firstDiff; row.prog = show(built).slice(0, 400); row.bsize = size(built);
    if (j.wrongWish) row.ownFail = true;
    if (!j.lost) { try { const j3 = judge3Edges(pr); const jj = judge(pr, built, [{ name: 'judge3', ins: j3, outs: j3.map(oracle) }], [], []); row.right3 = !jj.lost; } catch { } }
  }
  void run;
  lines.push(JSON.stringify(row));
  process.stderr.write(`${NAME} ${BENCH} shard ${SHARD}: ${lines.length} done, ${((Date.now() - T00) / 1000).toFixed(0)}s; last: size ${h.size} ${built ? (row.right ? 'right' : 'WRONG') : "can't (" + cant + ')'} ${row.ms}ms checks ${checks}\n`);
});
if (process.env.STATS && gen.fast) { const f = gen.fast; console.error(`fastnet: wish hit ${f.nWishHit} miss ${f.nWishMiss}; row hit ${f.nRowHit} miss ${f.nRowMiss}`); }
mkdirSync(HERE + 'results', { recursive: true });
writeFileSync(`${HERE}results/cb${process.env.ALLV === "1" ? "A" : ""}_${NAME}${TAGX}_${BENCH}_${SHARD}.jsonl`, lines.join('\n') + '\n');
console.log(`${NAME} ${BENCH} shard ${SHARD} done: ${lines.length} programs in ${((Date.now() - T00) / 1000).toFixed(0)}s`);
