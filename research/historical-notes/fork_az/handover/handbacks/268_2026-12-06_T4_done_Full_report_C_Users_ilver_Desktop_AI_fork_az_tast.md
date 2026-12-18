time: 2026-12-06T21:47:45.298Z
source: agent-ad7553b18a43d6296.jsonl
(helper output, saved verbatim; not owner text)

T4 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\taste\t4\REPORT.md (pass lines written first in PASS_LINES.md in the same folder). I did not change fork_az/work. Scratch file deleted; folder is about 50 MB.

VERDICT: The arena finds rewrite laws by itself with no human rules, and it finds a few laws the textbook list lacks. Those extra laws do not make programs shrink better than the textbook alone, so T3 FAILS. "Taste = canonical form" is only half shown.

Method: I listed all 4.95M trees up to size 8 (no dedupe), which fall into 27,234 behaviours. Pairs of different programs with the same behaviour were turned into pattern rules with variables (anti-unification). Every kept rule is exactly verified, not sampled: the operations work bit by bit, so a rule with k variables is true for all functions iff it holds on all 2^k bit settings. Of 70,514 candidate rules, 67,778 were true.

Results:
- **T1 (rediscovery): PASS, with a caveat.** 38 of 42 in-range textbook boolean laws were found (90.5%). Two of the 44 listed laws are too big to mine. The miner's pair sampling was changed 3 times after I saw which laws were missing. Recall went 59.5%, then 78.6%, then 81.0%, then 90.5%. So 90.5% is not a blind number, and the first run (59.5%) was the blind one. The four laws still missed are in the report.
  - Number world: 17 of 22 in-range laws found (77.3%), below the 80% line. It is tiny, with one input variable, so it rarely sees three distinct sub-terms. I did not do T2 or T3 there.
- **From scratch, no human rules.** Adding rules one at a time only if the earlier ones could not derive them gives 88 rules. It contains the textbook constant laws, double negation, idempotence, absorption, XOR cancellation and commutativity. A bounded search from the 44-law textbook list derives 97.5% of the 8,676 verified rules of size <= 12, so the textbook is nearly complete at small size.
- **T2 (laws not in the textbook): PASS on count, weak on meaning.**
  - Four clean families came from the size <= 12 pool, for example (a&b ^ c) | b = b | c, and ((a|b)^c) | a = a | (b^c).
  - A sample of larger rules gave more, including a one-node-shorter if-then-else form: (a&b)|(~b&c) = (b&(a^c))^c, 8 nodes down to 7.
  - Most of them are one kind of rule: inside "a | [...]", copies of a inside can be changed. Each was verified exactly and on 200 random functions.
  - Big caveat: "not derived" only means the textbook search (20,000 to 40,000 states) did not find a path. Boolean algebra is complete, so all of them follow from the textbook with case analysis. Many of the roughly 167 families in the larger sample are boring; I trust only about 6.
- **T3 (shrinking 5,000 random programs, sizes 7-12, exact minimum from the table): FAIL.** The share reaching the true minimum:

| Rule set | Reaches true minimum |
|---|---|
| none | 2.8% |
| textbook | 98.0% |
| discovered, 88 rules | 97.7% |
| textbook + discovered | 99.0% |
| random 88 from all verified rules | 2.8 to 3.2% |
| random 88 from the size <= 12 rules | 29 to 44% |

  - The discovered set is 0.3 points below textbook, against a pass line of +3. It beats the random sets by a wide margin.
  - The early-kill check on 300 programs showed no gain (98.7% vs 98.7%); I ran all 5,000 anyway.
  - Post-hoc, with a tight budget of 60 states, textbook + discovered beats textbook alone by about 4 points (96.3% vs 92.2%). Discovered alone is below textbook there (88.9%).
  - The test sits near its ceiling, so search budget matters more than the rule choice.
- **T4 (what is the difference): PASS.** I classified 8,204 same-behaviour pairs and showed 10 examples in plain words. All 10 were re-checked on all 64 inputs.
  - Random pairs: 66% only swap order, 31% are same size built differently, and 36% share no inner piece.
  - Smallest vs bigger program: the bigger one is mostly the smaller one padded with a piece that cancels, such as F^x, ~T, or a repeated variable. In 74% of those pairs the smaller one is also shallower. Sharing a piece never helped step cost.

Limits:
- Trees only up to size 8, and pairs were sampled, not all taken.
- The textbook list is 44 laws written from memory.
- The rewriter is a plain best-first search, not a real e-graph.
- "Elegant" was measured only as size.

3 best next ideas (untested proposals):
1. Give the arena one "context" rule type (a | [... a ...] -> a | [... F ...]). Most of the T2 laws are instances of it. Then test the shrink gain at a tight budget.
2. Judge taste by cost plus the reason rule for each rewrite. Check whether the same rules appear on the real function pool in night2/a.
3. Move to a bigger bitwise world (8 variables) or the number world with 2 inputs, where the exact bit check still works.

I would drop this line if, at sizes 10-12 with a tight budget, the discovered rules still do not beat the textbook alone, and the night2 real-code pool shows no rule beyond textbook algebra.
