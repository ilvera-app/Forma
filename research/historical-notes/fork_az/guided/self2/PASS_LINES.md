# SELF2 pass lines (written 2026-12-08 BEFORE any SELF2 number; grow1 harness + results read)
World: stored-output level (grow1 hash matrix, 12,395 real pieces, strict removal per target, picker twin+vote). Self-generation in this world = verified COMPOSITIONS
computed at output level (case-split f(x) if class(x) else g(x)); chains/glue that need running code are NOT done (stub, said plainly). Other helpers
(algo1, learn1, prove1, k2 composite, arena2 macros) had not landed: STUBBED, not used.
Setup (fixed now): S0 = 600 random pieces (seed 1). Reservoir = all other pieces. ROUNDS = 8 target. Aid per round = 800 reservoir pieces (arm-dependent choice).
ARENA (self-generation targets, never evaluation targets): 400 reservoir pieces fixed at start, removed from the reservoir.
Self-gen item = composite verified: fits the 20 examples of the arena member, then >=99% of probes in VERIFY columns (631..1246) AND is non-constant AND not
behaviour-identical (>=99.5%) to any piece in memory. AUDIT columns (1247..1862) are used ONLY for the audit, never for acceptance.
ARMS (same aid size every round, same seeds): C0 outside only; CR outside + random reservoir pieces of the same count as F's macros (same-size control);
F outside + macros; M1 failure-driven targeted fetch (aid chosen nearest to unsolved dev members) + macros, compared to F (random fetch) and C0;
M2 frontier curriculum (arena members with best partial fit 60..98% first) vs random arena order (= F); M3 compounding macros (macros may be components of later
macros) vs base-only (= F); M4 false-friend self-play (decoy composites that fit 20 examples but fail verify are stored as NEGATIVES; twin question choice
prefers inputs that kill known decoys) vs F.
RATCHET (fixed): keep round iff dT1>=0 and dT2>=0 (target counts) and regression loss <= 3 targets (noise floor: grow1 saw 5 targets lost 2.4k->all by any picker).
Regression set = T1/T2 targets solved at last kept round + arena members rebuilt. On fail: retry with aid only, then no change. Logged with reason.
Ratchet decisions look at T1/T2 so kept-curve is mildly optimistic; the all-accepted curve (no rollbacks) is also logged and used for fits.
PASS LINES:
 S1 (self-gen works): >= 30 verified macros per round on average (of 400 arena), hand check 20: >= 14 real compositions (not trivial wrapper/copy).
 S2 (beats same-size control): F rebuilt at final round > CR rebuilt, paired bootstrap over libraries 95% interval of difference excludes 0 (T1 and T2 pooled).
 S3 (aid falls): AID INDEX = outside pieces / (outside + verified macros) per round. "Aid falls" only if it decreases over rounds with fixed aid size AND macros count rises. Reported plain either way.
 S4 audit: macros audit error rate with Wilson 95%; pass if upper bound <= 1%. (outside pieces are real runs; assumed right, said so)
 S5 each invented mechanism M1..M4 counts only if its final rebuilt beats its named comparator by >= +1.0 point with paired interval excluding 0. Else FAIL, written FAIL.
 S6 growth: exponential claim only if exponential fit beats log-linear AND saturating by AIC on rebuilt vs round with prediction on the held-back last 2 rounds.
Never rounded: failed line = FAIL. Composite intelligence (fixed): mean of [T1%/ceil1, T2%/ceil2, tie-pick accuracy, audit pass share], ceilings 45.8 and 14.6 (grow1 oracle).
MRR(183), bug-pair separation, intent-loop questions: from other helpers, not in this loop (STUB: shown as n/a).
Learning speed = d(rebuilt)/d(CPU-hour), per round and per new piece; time-to-level (30/35/40 %) in rounds and CPU-min when reached.
## Amendment (before any result of the full run): ROUNDS=12 (reservoir allows 12 x 800), BUDGET = 150 arena tries per round per arm (all arms equal), probes
split interleaved: VERIFY = even columns of 631..1862, AUDIT = odd columns (first try used last 600 columns = random strings: shifted distribution). Case-split classes: 32 simple + 280 pair-combined. Smoke test (1 round, 1 arm) gave 1 macro of 150 tries; S1 (>=30 macros/round) is therefore expected to FAIL; not changed.
Cross-check: arena2 (real node search) got 6 macros of 229 arena members in round 1 (2.6%).
## Amendment 2 (written after the first ratchet run and the no-ratchet run, BEFORE any v2 / M4 / M5 / M6 number)
Seen so far (v1): strict ratchet freezes the loop from round 6-7 (false friends lose 4-6 targets whenever data is added, rule allows 3); macros: 15 of 1800 tries, audit pass ~50%.
So: (a) v2 = no-ratchet run as the main curve (strict ratchet verdict still logged per round as 'would keep / would roll back'); (b) v2 adds a CONFIRM tier: a macro enters only if it also matches
the arena member on a second disjoint probe set (CONF), audit uses a third (AUD). Columns 631.. split 3 ways. PASS S4 unchanged (audit upper bound <= 1%).
(c) M5 = dedup+non-constant gate then random fetch, M6 = diversity fetch (lowest max-agreement to memory) both vs random fetch C0; bar S5.
(d) M4 (false-friend self-play, built as a LEARNED PICKER): training tasks = ARENA + DEV members (never in memory, never evaluated) with ground truth from their own rows; candidates fit all/best examples after the same 3 twin questions;
logistic regression on candidate features (log length, length rank, consensus share, behaviour-cluster size, number of candidates, old/new origin) retrained every round on the last 3 rounds of tasks.
Control: same model trained with labels shuffled within task. Bar: learned picker beats twin+vote by >= +1.0 points on T1 at round 12 with paired interval above 0 AND beats shuffled control; T2 reported.
M1 (targeted fetch) already failed in v1 (-9 to -17 points); reported as FAIL.
