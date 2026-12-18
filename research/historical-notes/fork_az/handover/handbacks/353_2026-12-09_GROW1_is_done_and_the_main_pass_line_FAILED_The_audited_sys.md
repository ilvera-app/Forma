time: 2026-12-09T14:21:34.970Z
source: agent-a7fce7b1023aa2534.jsonl
(helper output, saved verbatim; not owner text)

GROW1 is done and the main pass line FAILED. The audited system gained only +1.4 points of coverage over 6 rounds, against the +5 line. I wrote the report to fork_az/guided/grow1/REPORT.md. PASS_LINES.md was written before any growth result, and I appended one line to the end of fork_az/guided/MASTER.md rather than to a section-6 heading.

**What I built** (all in fork_az/guided/grow1/; nothing else was changed):
- **Interpreter:** interp3.js is the DERIVE1 level-3 interpreter plus a model it is handed at start. Every UNKNOWN stop now records what is missing, e.g. a global name, a node module, a denied property, the step cap, or a conservative rule. It runs only under `node --permission`.
- **Gap miner and learner:** grow.py picks the top 3 gaps per round by blocked train functions. Each gap has a fixed menu of candidates, written before round 1 and never changed: the real host global, the real node module (path also as posix/win32), an unlocked property, a bigger step cap, or an unlocked instanceof rule.
- **Audit:** a candidate is accepted only if the newly understood positions match the stored real outputs at 99% or better on both halves of the 480 inputs, with at least 2 train functions newly understood and no earlier position changed.
- **Protocol:** whole-library folds as in PRED1, growth from train-side evidence only, 8 rounds.

**Pass lines**

| line | result | verdict |
|---|---|---|
| P1: coverage on held-out no-twin +5 points over 6 rounds | MAIN 92.26 → 93.63, +1.37 [0.84, 1.87] | FAIL |
| P2: wrong promotions ≤ 1% | 2 of 9 distinct entries wrong when checked on all functions (deny:constructor 93.9%, mod:url 91.2%); 2 of 33 fold-entries = 6%; 5.8% of newly understood held-out positions wrong | FAIL |
| P3: curve bends upward | Saturating wins; exponential is worse than log by AIC (+10.3 [8.1, 12.5]); concave and flat after round 3 | FAIL |
| P4: exact ≥ +1.0, AUC ≥ 0.9, ECE ≤ 0.02 | No-twin exact +1.12 [0.62, 1.57]; AUC 0.924; ECE 0.004 | PASS on the point value (interval lower bound is 0.62) |
| Leak test (scramble held-out outputs, regrow fold 0) | Promoted model identical every round | PASS |

**Controls** (no-twin coverage change, round 0 to 6):
- **No audit:** +5.83 [3.37, 9.62] coverage and about +5 exact. But 5 of 26 distinct entries are wrong: instanceof 91.9%, path 88.3%, constructor 93.9%, url 91.2%, zlib 66.7%. 7.95% of its newly understood positions are wrong.
- **Loose audit (90% threshold):** +2.57 [1.78, 3.23].
- **Random gap order (3 seeds):** +0.7 to +0.8 at round 6, slower than ranking by blocked count.
- **Frozen model:** flat, as it must be.
- **Lookup predictor on the same gaps:** the 71 held-out functions newly understood by MAIN growth get 94.5% exact from the grown interpreter, against 7.7% for lookup.

**Findings**
- **One silent rule hid most of the "unknown branch" stops.** 228 of them were instanceof on interpreted constructors. The audit rejects unlocking it at 91.9% fidelity, so the largest gap (244 functions) stays open.
- **I found part of the cause but could not fix it inside the loop.** Error subclasses and unknown superclasses make the interpreter understand but get it wrong. A hand fix for the Error message raised fidelity only to 97.4%. That is a case where the system sees the problem but cannot repair it itself.
- **The strict 99% audit is expensive.** Unaudited, partly wrong understanding still beats lookup, which is right only about 5% where the interpreter does not understand. The audit leaves about 4 points of exact match on the table. A provisional tier carrying its measured reliability might pay off, but I did not test a per-gap gate in the mixture.
- **The audit is not a guarantee.** Two entries passed in one fold on a lucky train sample but are 91–94% right overall.
- **Path module:** the host path module does not reproduce the recorded outputs (88%), possibly a platform difference between where the outputs were recorded and this Windows machine.
- **Gap kinds with no generator** (need human code): for-of over unknown, tagged templates, private fields, the Function constructor, slow loops, and 54 untagged stops.

**Aid accounting**
- The rounds added zero new human code. Every grown entry still came from my fixed menu, so the learner chooses and verifies but does not invent new kinds of fix.
- All grown global and module entries are oracle-assisted, meaning the model calls the real host module or global inside the sandbox. Zero are oracle-free.
- The hand-written seed is about 118 behaviours (the 60 AST node handlers plus about 58 builtins). Against that, MAIN grew 6.6 entries per fold, so about 95% of the model is still hand-written at round 6.
- The small oracle-free test (dsl.py) found 1 of 5 path functions, isAbsolute, but only because I wrote a near-matching atom.

**Not done**
- Laws (learner c) were not wired in.
- Learner (b), helpers from other units, found zero blocked functions in this data, because every unknown require is a node core module.

**Caveats**
- Each arm is one run, except random order with 3 seeds.
- Intervals are bootstrap over library groups.
- Host is Windows, Node 24.

Next step: the real lever is new kinds of fix (repairing the interpreter faults the audit exposed), not more rounds. Those need human code for now.

Files are in /c/Users/ilver/Desktop/AI/fork_az/guided/grow1/:
- REPORT.md
- PASS_LINES.md
- interp3.js
- grow.py
- gl.py
- analysis.py
- post.py
- wrong.py
- leak.py
- dsl.py
- out/ (analysis.txt, post.txt, wrong_entries.json, rejections.json, dsl.json, log_*.json)
