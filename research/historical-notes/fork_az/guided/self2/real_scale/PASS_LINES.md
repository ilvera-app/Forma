# SELF2 pass lines (written BEFORE any guide training or held-out search on the real pool)

Work folder: fork_az/guided/self2/real_scale/ (guided/self2/ already held old 12-08 files; left untouched).

## What was done before this file (only these)
- Built the real pool (pool.py) from real code: JS functions (npm pools + cloned repos; parsed by acorn and run, both under
  node --permission, cleared env) and Python functions (stdlib + site-packages), plus the 52 SELF1 textbook tasks.
- Smoke test of the search on 8 SELF1 textbook tasks (plain, 50k): only to check the code runs.
- No search on any real-pool task yet. No guide trained yet.

## Pool and splits (fixed now)
- A task = one behaviour of a real function on the exact world: for width w, inputs x,y < 2^w go to the real function;
  the output must be an integer (or boolean) on all 78,376 points, and is taken mod 2^w.
- Split BY FAMILY (npm package / repo / Python top package): sha256(family) % 100 < 30 -> HELD-OUT, 30..41 -> VAL, else TRAIN.
- REAL held-out: see counts + sha256 below (filled in by pool.py output, before any search).
- Second held-out: the old 86 (sha256 e68c486bd8795064...). Their behaviours are dropped from train/val.
- No held-out behaviour (real or old 86) is ever stored as training data (tasks, mutations, hindsight are filtered).

## Fixed compute
- Held-out: 50,000 row-ops per task, every config. Guided configs: 70% guided costs, then 30% plain (uniform) costs.
- Training searches: 200,000 per task (round 1 plain, round 2 guided+30% plain on the still-unsolved).
- Data per config: solved train tasks + 10 CodeIt-style mutations each + up to 5 hindsight programs per search.

## Configs
- Data-scaling: nested subsets of TRAIN (prefixes of a per-seed permutation): N = 25, 50, 100, 200, all; seeds 0,1 (owner cut the time box to ~2 h at 21:17, before any real-pool search).
  Models: NN guide (main), KNN (same data). N = 0 is plain search.
- Plain controls: 50k (1x), 500k (10x), and 2M (40x) if time allows.
- Continual run: DROPPED (2 h time box).
- Blocks: kept only if they lower search work on VAL; otherwise no blocks (default: no blocks).

## Pass lines (main = REAL held-out)
- (a) Rise with data: fit solved = a + b*log2(N) over N in {25..all} x 2 seeds (NN guide). Bootstrap over held-out tasks
  (and seeds): 95% interval of b above 0. Also reported (not gating): slope over N >= 100 only, and the last doubling gain.
- (b) The NN guide at N = all (mean over 2 seeds, 50k) solves MORE real held-out tasks than plain search at 500k (10x).
- (c) Shape: fit linear-in-N, log-in-N, power-law (a + c*N^k) to mean solved vs N by AICc; report the winner; no claim
  of "keeps rising" unless the upper-half slope interval is above 0.
- (d) 0 wrong: every held-out solution passes all 77,912 proof points + scalar judge (200 points); every stored training
  program re-checked at the end.
- Also reported (not gating): same numbers on the old 86; guide vs KNN vs FREQ on held-out; search work per solve
  (geometric mean, and on the common set solved by plain 50k); train work per newly solved task as N grows.

## Pool numbers (pool.py output, 21:22, before any search on the pool)
- Real code: JS 22,214 candidates -> 3,864 integer functions; Python 2,068 -> 267; plus 53 SELF1 textbook tasks.
- After behaviour dedupe: 916 distinct tasks (3 leaf behaviours dropped, 18 train/val tasks equal to an old-86 task dropped).
- HELD-OUT 242 tasks / 96 families (174 JS, 38 Python, 30 textbook: the textbook family hashed into held-out).
  sha256 over (name, probe row) of held-out: `18265b7754abcf6ff9cb311eabece67e6562f9f45cfc3a7435104cea9a84c9e1`
  4 of them equal an old-86 behaviour.
- TRAIN 533 tasks / 184 families; VAL 141 tasks / 36 families.
