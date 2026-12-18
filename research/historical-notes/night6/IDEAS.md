# N6 round 2 ideas (2026-12-06). ALL PROPOSALS. Written before any number.
Web check (1 search, short): "code -> execution/behaviour" learning is KNOWN at LLM scale: TRACED (2306.07487, trace pretraining, tested on clone retrieval),
CodeExecutor (2305.05383), Meta CWM (2510.02387, execution-trace mid-training). Behaviour-based clone finding is old (EQMiner-type work). So nothing below is
"new to the world"; the only new part is: tiny CPU model, free labels from OUR 6,845 runnable functions, tested against our word baseline. I did not search deeper.

1. CODE -> BEHAVIOUR SKETCH (T1, tested). Learn, from source only, the "profile" of which of 1,262 fixed probes give a useful (non-junk) answer.
   Use the predicted profile as the meaning vector to find twins, also for functions that cannot run (coverage wall).
2. CURRICULUM FROM TINY (T2, tested). Train that predictor on the smallest functions only; test on big queries. Does small teach big?
3. TRACE TWINS: record which branches run per probe (counter markers, like N3-A). Same output + different trace = different algorithm, same job. Pairs = free "algorithm-level" teaching pairs. (needs new harness; not run)
4. LAW FINGERPRINT, TESTED NOT PROVEN: 40 cheap relations (f(f x)=f x, f(upper x)=f x, f(a+b)=f a+f b, reverse commute, length monotone...) checked by running on all runnable functions. Meaning = which laws hold. Works for functions whose outputs differ on edge cases but obey the same laws. (N3-C only used PROVEN laws, 17%; tested laws cover all.) (not run)
5. N-VERSION JUDGE: when 3+ independent twins exist, the odd one out on a probe is likely the buggy one. Free judge with no tests. (N5 found only 43 bug pairs with a twin: coverage wall; likely dead. not run)
6. PROBE DESIGN BY MEMORY: pick the 30 probes that split the pool best (greedy information gain), so each new function is fingerprinted with 30 calls not 1,262. Faster, smaller. (cheap; not run)
7. CONCEPT SATURATION: count distinct behaviour clusters vs sample size (species curve, Chao1). If it saturates, memory can be finite; if not, finding stays long-tail. (cheap on H; not run)
8. DATAFLOW-SLICE MEMORY: store per function the behaviour of its SUB-expressions (statement-level slices run with captured values), so a big function is found by parts. Compositional finding. (needs slicer; heavy)
9. DISAGREEMENT-DRIVEN TWINS: functions that agree on 95% of probes but differ on 5% are "cousins with a bug or option". Mine the 5% as a "difference concept" (e.g. trims or not). Use as repair vocabulary: differences seen between cousins become the edit library (instead of git history, which gave 8% reach in J1). (cheap on H; not run)
10. BEHAVIOUR-GUIDED DEDUP OF TRAINING DATA: before any training, remove behaviour-duplicates (same function copied across packages) -> checks whether past "learning" results were inflated by copies. (cheap; not run)
11. TRACE-LENGTH COST AS MEANING: steps executed per probe (instruction count) is a free "algorithm fingerprint" (linear vs quadratic). Needs counters. (not run)
12. SELF-PLAY PROBE GAME: model proposes an input that makes two near-twins differ; the free judge says yes/no; learn to ask discriminating questions. (not run)

Chosen cheapest decisive: T1 (1) and T2 (2): both reuse night2/a's saved data, test questions (183 queries, same candidates), no new running of third-party code.
