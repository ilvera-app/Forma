# COMP1 pass lines (written 2026-12-08 BEFORE any COMP1 number; seen: TONIGHT, pick2/arena2/k2/self2 reports, night3/b + arena2 scripts, store1 design, grow1 harness)
Question: does memory COMPOUND when verified BUILD solutions are added as NEW pieces (new behaviour, not copies), under a leak-free protocol?

## Fixed protocol
- Eval sets: T1 and T2 of grow1 (strict removal as grow1). Fixed subsets: 120 of T1 + 120 of T2, random seed 20261208 (drawn once, never changed). Time feasibility = BUILD with a fixed pair budget (K1=50 x K2=120 pairs per target, the "small budget" of arena2 part C, which solved the same count as the big search there); this is set for ALL BUILD runs, same for every arm.
- Experience stream E: 240 tasks from T3 (pick2: 400 real tasks, libraries disjoint from T1 and T2), random order, seed 20261208. Solved or unsolved, nothing filtered. E tasks are NEVER eval targets and E target pieces are NEVER in memory.
- Memory: 2.4k = the 2,447 executable pieces; 5k = 5,000 random pieces of the 12.3k store minus E targets (seed fixed). BUILD runs only at 2.4k (a 5k BUILD costs ~1,000 s per target, not feasible tonight: g2 res5k). 5k is measured at the single-piece level (FIND with the twin+vote picker) only. Anything not run = NOT RUN.
- Training pass: each E task solved by BUILD (2 judge questions as arena2 BUILDQ) from memory without its relatives. VERIFIED = on unseen inputs >= 99% of all and >= 95% of informative (night2/b rule). Verified -> new piece = the found program's behaviour (fingerprint run in the sandbox on all inputs), provenance = base pieces used + the E task. Behaviour-duplicates of existing memory pieces are dropped (nothing new).
- Strict removal for new pieces, per eval target t: drop piece p if the E task of p is related to t (pick2 rel matrix R: same stem, author/repo, shared dependency, source overlap > 0.3), or any base piece of p is in t's removed set.
- Arms (same picker, same memory, same removals): FROZEN; EXP (memory + experience pieces); RVO (+ same count of random real T3 tasks not in E, no BUILD filter); RVE (+ same count of random E tasks regardless of solved); TW (+ same count of twin copies of random existing pieces; behaviour-identical). 20 random draws for the three controls; EXP is one deterministic set. Picker: twin+vote (grow1).
- Score: strict judge = grow1 ok (>=99% all, >=95% informative on unseen test inputs). Paired bootstrap over libraries (2000 resamples) for differences.
- Leak test (must pass): score EXP again after deleting, for each target, every new piece whose E task has ANY looser relation to the target (same stem prefix of 4 letters, or source 4-gram Jaccard > 0.1, or shared author/repo/dependency) AND every new piece whose behaviour equals the target's own label (>= 99% test agreement) while the frozen memory has no such piece (= the answer key). EXP gain after this deletion must stay >= the pass line.

## Pass lines (all must hold; "partly" = FAIL)
- C1 (main): EXP - RVO >= +3 targets of the 240-subset (T1s+T2s pooled, 2.4k, single-piece level), paired interval lower end > 0.
- C2: EXP - RVE >= +3 AND EXP - TW >= +3 (not only "more data" / "more of the same").
- C3 (leak): C1 still holds after the leak-test deletion.
- C4 (hand check): >= 70% of 20 new pieces (all if fewer than 20) are real compositions (not a copy, constant, or text wrapper), hand read.
- C5 (BUILD level, 2.4k, 240 subset): EXP - RVO >= +3 targets with BUILD at eval time (new pieces usable inside programs).
- C6 (rare check): composition-new pieces (verified, and NO single memory piece solves the task) >= 5% of E tasks (>= 12 of 240). If < 5%: say so and extrapolate how many E tasks would be needed for +3 targets (with interval).
- C7 (cache): report BUILD time and hit rate with vs without the pair-result cache (no pass line; measured).
KILL: if after the training pass fewer than 5 composition-new pieces exist, C1 is declared FAIL without further eval (the controls and the single-piece eval are still run, as diagnostic).
Never rounded: a failed line is reported as FAIL.

## AMENDMENT 1 (written before any evaluation number; training-pass numbers were already visible)
The second half of the leak test as first written ("delete every new piece whose behaviour equals the target's label when the frozen memory has none") is degenerate: it deletes every possible gain by definition. Replaced by: (a) loose-relation deletion (same first 4 letters of the library name, or source 4-gram Jaccard > 0.1 with the E-task piece, on top of the rel matrix); (b) a list of every gained target with the responsible piece, its E task and library, read by hand; (c) the control arms RVO/RVE get the same strict removal. C3 = C1 still holds with arm EXPL (loose deletion). Everything else unchanged.
Also: BUILD time cap is 45 s per target for the base search (extra pieces' pairs are not capped), full pair budget otherwise (not the small budget; the earlier K1/K2 line above is superseded: full search, mean 17 s at 2.4k in night3/b).
