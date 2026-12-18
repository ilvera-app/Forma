time: 2026-12-07T20:33:16.810Z
source: agent-a8da7d333b4bc650a.jsonl
(helper output, saved verbatim; not owner text)

# CTX1 report (Write refused REPORT.md, so the full report is here; files are in C:\Users\ilver\Desktop\AI\fork_az\guided\ctx1\)
Plain words. Pass lines were written first in ctx1/PASS_LINES.md. One addendum was added after I saw only the yield, no result. Everything is a PROPOSAL. Every hand check was done by me (a model), not a human.

## Verdict in one line
Context can be read from public signals, but only partly. Developers' commits differ by context in how much perf work they do (7% to 48% of commits). A context-based taste does NOT predict which side is the "after" (fails in 9 of 9 runs). The direction of change per axis does NOT differ by context. The quality-brief idea works in the exact worlds (4 of 5 functions get different best programs), mostly because the brief changes the allowed primitives.

## Q1 Is context observable? (454 repos: bd3 404 + bd2 50, small npm libraries)
Signals: keywords, description, README, dependency names, layout (bin/bench/src), and source counts (workers, async, streams, io modules, assert/throw, eval, regex, bit ops, math, dom, crypto, cli, classes, exports, loops, higher-order calls, typed arrays).
Three clusterings: v1 (k=6, README boilerplate left in), v2 (k=6, boilerplate removed), k=4.

| line | v1 | v2 | k=4 |
|---|---|---|---|
| Q1a stability, mean ARI over 30 resamples, need >= 0.60 | 0.82 PASS | 0.57 FAIL | 0.82 PASS |
| Q1b declared view vs code view, NMI vs shuffle 95th | 0.19 vs 0.026 PASS | 0.19 vs 0.026 PASS | 0.14 vs 0.015 PASS |
| Q1c sizes (>= 4 clusters of >= 20, none over 50%) | PASS | PASS | PASS (largest 46%) |
| Q1d hand check, 20 repos, need 15 | 18/20 | 18/20 | about 16/20 |
| Q1e agreement with my 7-name keyword rule (ARI, a fact) | 0.095 | 0.133 | 0.094 |

- No single clustering passes everything. v2 (used for the pair analysis) FAILS stability at k=6. k=4 and k=5 are stable (0.86 and 0.84 in the v2 features). v1 is stable but partly README style (badges, "npm", "https"), so I do not trust it as "contexts".
- v2 clusters: stream/IO/files (76), spec polyfills and primitives (48), parsers/formatters (120), terminal/string/colour (39), markdown/unified ecosystem (54), generic value utilities (117). Misses: follow-redirects and glob-parent are in the wrong cluster; chai is not a parser.
- The 7 expected names (server, parsing, math, CLI, UI, crypto, core) are NOT what the data finds. Agreement with my keyword rule is near zero. Math, UI and crypto are tiny or mixed.
- The population is small libraries. There are almost no real servers and no proof cores. So the owner's two examples (server hot path, core with proofs) could NOT be tested directly.

## Q2 Do developers' choices differ by context?
Pairs: 4,999 refactor/perf/cleanup commit pairs from 334 repos.
- P strict (identical hash on all 1,262 night4 probe calls, both sides >= 10 non-throwing calls, >= 3 distinct outputs): 550 pairs, 157 repos. D1 (>= 300 pairs, >= 50 repos) PASS. D2 hand check of 20: 18/20 are really "same job, tidied or sped up" (PASS). Two misses: marked adds a try/catch, big-integer adds trim().
- PL loose (>= 5 calls, >= 2 outputs): 666 pairs, 183 repos.
- M message-only, no behaviour check: 4,999 pairs. Purity hand check 9/20 = 45%, which FAILS the 70% line. M hides fixes and features, so it is never called behaviour-preserving.
- Yield was low: about 6% of runnable pairs are identical. Most failures are extraction (uses `this`, captured params, anonymous exports).
- Steps axis = loop iterations + function entries + built-in work (counter code copied from eff/prof.js). Instrumenting changed no result: 1,332 of 1,332 runs have the same hashes. GROWTH CLASS was NOT measured (no per-function size generators). Robustness is equal by construction on preserving pairs, so it was not measured.

Per axis (after minus before, repo-bootstrap 95%):
- "Shorter" is NOT the common direction. Share of decisive pairs where after is shorter: M 51.8% [48.5, 55.0]; P 55.4% [44.4, 64.4]; PL 56.2% [47.0, 64.5]. The line (lower bound >= 55%) is not met anywhere.
- P: allocations fall, net (share fell minus share rose) +0.07 [+0.02, +0.11]. Steps fell 15%, rose 12%, net +0.03 [-0.02, +0.08] (no clear move). Tokens, branches, loops, depth, duplicates and built-in calls: no move.
- M: built-in calls net +0.04 [+0.02, +0.07]; allocations +0.03 [+0.01, +0.04].
- On P by commit label: perf commits cut allocations (net +0.16 [+0.07, +0.24]) but steps only weakly (+0.10 [-0.01, +0.21]). Simplify commits leave steps alone (-0.01 [-0.07, +0.04]).

Does direction differ by context? (permutation test: context labels shuffled across repos, Holm over axes)
- The line as I wrote it (spread of the share where the axis fell): M PASSES. v2: branches, loops, dup6, alloc. v1: 7 axes. k=4: branches, dup6, alloc. P and PL: no axis passes.
- That line was too loose: it also counts "this context changes this axis less often". Direction only (among pairs where the axis moved, the share that fell): NO axis passes in any of the 9 runs (3 tiers x 3 context definitions). So contexts differ in HOW OFTEN something changes (markdown-ecosystem commits change little), NOT in WHICH WAY. The literal line is met on M, but the thing the idea needs (direction) is not shown.
- The one cell that moves hard is the core/polyfill context: after is shorter in 57% vs longer in 23% (n=74 pairs, 24 repos, net +0.34 [+0.10, +0.56]). It is one cell of 54 tested, so it is a lead, not a result.
- Commit-type mix (perf vs simplify) differs by context. M p = 0.0025 (v2), 0.001 (v1), 0.008 (k=4). P p = 0.06, 0.019, 0.002. PL p = 0.0015, 0.001, and 0.0005. In v2 the perf share is: core/polyfills 7%, markdown ecosystem 9%, stream/IO 26%, parsers 28%, generic utilities 40%, terminal/strings 48% (overall 29%). So "perf dominates server and parsing" is NOT what the data says. IO and parsing are at the average. Perf is highest in string/terminal and generic utility libraries. It is lowest in spec-bound core shims and the markdown ecosystem. That is the closest thing to the owner's insight I can show: core, spec-bound code simplifies and rarely optimises.
- Testable contexts (>= 30 pairs from >= 8 repos): all 6 on M, but only 3 of 6 on strict P (v2: parsers 191, markdown 65, utilities 242 pairs; core 6, IO 17, terminal 29 are too few). Per-context statistics on strict pairs are thin and the intervals are wide.

## Q3 Does a context taste predict the "after" side? (repo-held-out, 5-fold x 20, random order)
Context taste = per-context weights shrunk toward global weights, shrink chosen inside training folds. The shuffled control runs the same pipeline with context labels permuted across repos.

| tier / context | GLOBAL | CONTEXT | SHORTER | COMMIT-TYPE | shuffled ctx | verdict |
|---|---|---|---|---|---|---|
| M v2 (4,999) | 51.8 [50.0,53.5] | 51.3 [49.9,53.0] | 51.5 [48.7,53.9] | 52.4 [50.9,54.1] | 51.6 | FAIL |
| M v1 | 51.8 | 51.7 [50.4,53.0] | 51.5 | 52.4 | 51.6 | FAIL |
| M k=4 | 51.8 | 51.6 | 51.5 | 52.4 | 51.6 | FAIL |
| P v2 (550) | 49.7 [45.2,54.8] | 55.0 [50.9,58.9] | 54.3 [45.9,61.1] | 52.6 [49.2,56.3] | 50.2 | FAIL (not >= SHORTER + 3) |
| P v1 | 49.7 | 50.7 | 54.3 | 52.6 | 51.3 | FAIL |
| P k=4 | 49.7 | 53.9 | 54.3 | 52.6 | 50.9 | FAIL |
| PL v2 (666) | 49.9 | 52.5 | 55.0 | 51.6 | 51.4 | FAIL |
| PL v1 | 49.9 | 50.6 | 55.0 | 51.6 | 52.2 | FAIL |
| PL k=4 | 49.9 | 54.1 [51.0,56.7] | 55.0 | not shown | 52.5 | FAIL |
(Coin = 50.0.)
- The line missed every time: the context model is not >= 3 points above "shorter". The best case is P v2, 0.7 points above.
- Where context beats global (P v2, P k=4, PL k=4), the global model itself sits at a coin (49.7%). That means "global fits nothing", not "context finds something".
- "Shorter" is the best simple rule (about 54-55% on strict pairs, interval includes 50%).
- Plainly: "context-conditioned taste predicts better" is NOT shown.
- The only small hint: commit type (perf vs simplify, readable from the message, i.e. a STATED brief) helps a little on M (52.4% vs 51.8%), and the intervals overlap.

## Q4 Quality-brief language and 3 worked examples (design = proposal; examples = exact tests)
```
intent:  <cube>                                  # exact rows or laws (functional, unchanged)
brief:
  must:     [total, mem_safe, no_unsafe, api_stable, ...]   # hard predicates, never traded, tool-checked
  allow:    {ops: {and,or,not}, builtins: [...]}           # allowed primitives = "surface"
  minimise: [axis1 > axis2 > ...]  or weights {axis: w}     # exact axes, ordered or weighted
  context:  server | core | utility | ...                    # a PRESET of the above, user may override
axes (each exact, from tools): steps(n) + growth class (profiler), parallel depth, allocations,
  purity/shared mutation (closure flags), robustness classes (semantic diff), provable (inside the prover fragment),
  tree size, shared-DAG size, distinct primitives, reuse (library calls), API unchanged.
```
Taste = how a context weights these axes (a preset). Intent = cube + brief. Status: Q1 to Q3 say the preset cannot yet be LEARNED from commits. It has to be STATED by the owner or by the task.

Exact world: Boolean circuits on 3 variables. Cost axes: shared gates (DAG), tree size, depth (parallel latency), NOTs, distinct op kinds. Exhaustive search in C (every circuit up to a gate cap; every new gate must be a new function). Five functions: majority-3, mux, xor3 (adder sum), exactly-one-of-3, all-equal-3.
- Q4a: all 14 front members verified on all 8 rows: PASS.
- Q4b: the textbook form is dominated by a front point for 5 of 5: PASS. An exact tree-DP (unbounded gates) agrees with the front's min tree and min depth for all 5 in the all-ops world.
- Briefs:
  - SERVER: all ops; minimise depth, then gates, then tree.
  - CORE: only and/or/not (the provable fragment); minimise NOTs, then gates, then depth.
  - UTILITY: all ops; minimise tree, then depth, then gates.

| function | SERVER = UTILITY | CORE | differ? |
|---|---|---|---|
| maj3 | (a&b) \| (c&(a\|b)), 4 gates, depth 3 | same program | no |
| mux | b ^ (s & (a^b)), 3 gates | (s&a) \| (b&~s), 4 gates, 1 NOT | yes |
| xor3 | c ^ (a^b), 2 gates | 8 gates, tree 12, depth 6 (exact: no and/or/not circuit has fewer than 8 gates, one cost point) | yes |
| onehot3 | (a\|b) ^ (c\|(a&b)), 4 gates | 7 gates, 1 NOT, depth 5 | yes |
| alleq3 | ~((a^b)\|(a^c)), 4 gates | (b&(a&c)) \| ~(c\|(a\|b)), 6 gates | yes |

Count: 4 of 5 functions get different best programs under different briefs.
Honest limits:
- The difference comes from the allowed primitives (CORE bans xor). SERVER (depth first) and UTILITY (size first) give the SAME program for all 5.
- In the all-ops world no 3-variable function (0 of 256) has a depth vs size conflict. With and/or/not only, 14 of 256 do. Example: exactly-one-of-3 has tree 8 / depth 5 or tree 9 / depth 4. So a real "parallel vs simple" example needs a restricted primitive set or bigger functions. 4-variable functions were not searched (too slow).
- The fronts are exact only up to the gate cap (all-ops 6, and/or/not 7, xor3 8). The and/not-only circuit was found only for mux (7 gates). The others are "none within cap", not "impossible".
- The 3 briefs are my own choice. Nothing here shows a real project picks them.

## Caveats (not rounded away)
- The ruler for hand checks is me. 20-pair checks have about +-20 points of error.
- Contexts come from 454 small libraries, with no real servers or proof cores.
- Steps are a proxy counter. Growth class was not measured. Robustness is equal by construction. "Built-in use" is a static count.
- Pairs inside a repo are correlated (up to 84 per repo). All intervals and permutations resample or permute whole repos.
- TR-C's pairs were not merged (my own P set already passed D1). No cross-check with TR-C.
- A delete with a wildcard (cwd/*) was stopped by the safety check and I did not work around it. Scratch left: ctx1/units, ctx1/cwd, ctx1/pairs_raw.jsonl (old). Kept on purpose: pairs_results.jsonl (98 MB hash lists), pairs_dedup.json (9 MB). No processes of mine are running.

## Files (all in fork_az/guided/ctx1/)
PASS_LINES.md, ctx_feats.py, ctx_cluster*.py, ctx_cluster_out_*.json, ctx_labels_*.json, mine2.js, mk_tasks.py, run_ctx.py + harness_h.js (night4 closure + sandboxed hashing), steps_run.py + instr_srv.js, feat_pair.js, analyze.py, out_analyze_*.txt (M/P/PL x v1/v2/k4; *_q3old.txt = first M runs), typesplit.py, q4/dag.c, q4/briefs.py + briefs_out.txt, q4/pareto_td.py.

## Next ideas and drop line
Next 3 ideas:
1. Use the brief as a STATED input (commit-message type or the owner's one-line choice). Test that it moves exact axes (alloc yes, steps weakly), with a proper growth-class profiler once eff/ is done.
2. Get a population that really has the contexts (real servers, real core/proof code) and redo Q1 to Q3. The core/polyfill cell (shorter 57% vs 23%) is the only hint.
3. Bigger exact worlds (4-variable circuits, bit tricks with the pe judge) to find briefs where depth, size and primitives truly conflict.

Drop this line if: on a population with real servers and core code, the direction-only test still shows no axis and the context model still stays at the "shorter" level.
