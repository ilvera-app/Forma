# GC6 PASS LINES (written BEFORE any GC6 run; not changed after)

Question: GC5 rules find real bugs but cry wolf on clean code. Two fixes:
(1) a normal-input filter (no learning, a hand rule), (2) picking rules by nearest functions in vector space.

Sets: same as gc5: BUGGY 16, CLEAN 159 (gc5/tasks/real.jsonl, 6 leb128 read/readBn/write dropped as gc5).
Checks: the gc5 recorded checks are REUSED as they are (gc5/out/checks_real.jsonl, checks_t4.jsonl, same rules5.mjs,
same seeds, deterministic runs). GC6 adds no new rule and no new input. Same judge (gc5 judge4.mjs = gc4 judge).
Budget: 200 node calls per function, counted as gc5. A check the filter drops is never run and costs 0
(its input is known before running), except a round-trip check on a decoder (its input is the encoder's output):
that one costs 1 (the encoder call).

Honest note: the person writing this has read gc5's REPORT, claim list and hand labels (given as background),
so the gc5 finds and alarms are known. The filter below is a generic shape rule; its one free number is chosen on
T4 train only, by the grid below. Nothing is tuned on the real set.

## 1. Normal-input filter ("shape rule"), fixed now
Normal inputs N of a function:
- real set: the 3 shown examples + every recorded case of the function whose source is "harvest" (the library's own
  tests / README calls) or "libcall" (the library calling its own function), from cp1/rec/<lib>.cases.jsonl,
  with in1 bug inputs removed (as gc5). The other recorded sources (gen, aimed, trap, derived, src1) are machine-made
  inputs, not normal use, so they are NOT used. If a function has no harvest/libcall case, N = the 3 examples.
- T4 train: the 3 shown examples (T4 has no pool).
Shape, built from N, per path (path = argument index; "i[]" = elements of an array at i; "i{k}" = keys of an
object at i; "i{}" = values of an object at i; nested the same way, depth up to 4, deeper = not checked):
- kinds seen (null, undefined, bool, num, str, arr, obj, bytes, bigint, fn). A missing argument counts as undefined.
- num: all finite unless that exact non-finite value was seen; must be an integer if every seen number is an
  integer; must be >= 0 if every seen number is >= 0; must lie in [lo - m*d, hi + m*d], d = max(hi - lo, |lo|, |hi|, 1).
- str: every character's class was seen at that path (classes: a-z, A-Z, 0-9, whitespace, any other character
  is its own class); empty only if an empty string was seen; length <= 2 * longest seen + 10.
- arr / bytes / obj: empty only if an empty one was seen; length (keys for obj) <= 2 * longest seen + 10;
  arr elements and obj keys/values checked at their child paths (bytes values not checked).
- bool, bigint, fn: kind only.
A claim input is normal iff every argument is normal at its path. Claims on non-normal inputs do not count;
in arms f and vf such checks are skipped and the rule goes on to its next check.
Free number m: grid {0, 1, 10}, chosen on T4 train by arm f's (finds - alarms) (T4 find = label bug and the claim
is not broken by the intended ref code; T4 alarm = a claim the ref code also breaks); tie -> smaller m.

## 2. Vector rule pick, fixed now
Embedding: frozen Qwen2.5-Coder-0.5B, output of block 8, mean over tokens (as jepa1/embed.py), text = the function
source only (T4: prompt.function_source; real: function_source), max 256 tokens. Cosine similarity.
Train labels (T4 train, 100 functions, from the gc5 T4 checks): for each function n and rule r applicable there,
first violating check of r on the shown code: TP(n,r) = 1 if label bug and ref code does not break it;
FP(n,r) = 1 if ref code also breaks it.
Score of rule r for function f: s(f,r) = sum over the k nearest T4 train functions n of [TP(n,r) - w*FP(n,r)].
Rules applicable to f with s > 0 are believed, checked one by one in order of s (ties: gc5 library order), as gc5 arm c.
Free choices k in {5, 10, 20}, w in {0, 1}: chosen on T4 train by leave-one-out (neighbors exclude the function
itself) on arm v's (finds - alarms); tie -> k=10, then w=1. vf uses the same k, w.
No real-set label is used anywhere in training or choosing.

## 3. Arms (all on the same recorded checks, same budget)
 a  = all applicable rules, round robin (= gc5 arm a)
 f  = a + filter
 v  = vector pick
 vf = vector pick + filter
 vS = shuffled control for v: the T4 label rows (TP/FP per rule) are randomly permuted among the T4 train functions,
      then v is run unchanged; 50 permutations (seeds 0..49); per real function the score is averaged over them.

## 4. Scoring and judge
Per function score: BUGGY +1 if any claim judged FIND, CLEAN -1 if any claim (after hand check: any claim not a real bug
inside normal use). Report finds/16, alarms/159 with binomial SE; paired gaps on (finds - alarms) with paired SE
(sqrt(n) * sd of per-function differences, as gc5).
Every claim on clean code in every arm is hand-labelled: real bug / junk input / rule does not fit. gc5 hand labels are
reused only where the claim (function, rule, input) is the same as in gc5; all new claims are looked at by hand.
Every find is looked at; strict count drops "lucky" finds (judge says FIND but the rule's own reason is not the bug),
as gc5 did with percentile([]).

## 4b. Amendment A (added BEFORE any filter, vector or arm result; after build6.py made the normal pools)
While checking the 16 buggy functions' normal pools for leaks of in1 bug inputs (none found), I saw that when a
function has no harvest/libcall case, its 3 shown examples come from machine-made sources and are often junk
(e.g. ngeohash encode example ["hasOwnProperty", 9, 29]). 28 clean and 7 buggy functions have no harvest/libcall case.
The primary filter above is NOT changed (it stays the pass-line filter). A secondary variant is added and reported
next to it, labelled secondary:
 f2 / vf2: N = harvest/libcall cases only (examples kept only if their own src is harvest or libcall);
           a function with empty N has no known normal use, so none of its claims count.
Same m as the primary filter.

## 5. Lines
P1 PASS for vf: finds >= 6/16 AND alarms <= 20/159 (after hand check, strict finds also reported).
P2 PASS for learning: v beats vS on (finds - alarms) by > 2 paired SE. If not, written plainly: "does not beat".
P3 f is reported alone as a no-learning hand rule, with the same counts, and named as such.
P4 Rules: OMP_NUM_THREADS=2, Idle priority, at most one node + one python at a time, CPU under ~90%, no GPU, no network,
   nothing edited outside gc6/, no leftover processes.
