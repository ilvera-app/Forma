time: 2026-12-07T20:00:49.739Z
source: agent-ae74af0f3e9523b58.jsonl
(helper output, saved verbatim; not owner text)

LEAN1 is finished. The full report is in fork_az/guided/lean1/REPORT.md. The pass lines were written first in PASS_LINES.md and not moved.

**Verdict in one line:** Lean is fast enough as a safety gate behind the exact check. A tactic picker does not beat a fixed order here, and a Lean-proven rule store does not beat random true rules for shrinking.

**Setup**
- worldmodel/ and the kernel were not touched.
- No download was needed. Mathlib was already on disk in knowledge/mathlib, with the same Lean 4.36 and prebuilt.
- Lean ran at Idle priority with at most 2 processes. Peak RAM was 0.8 GB without Mathlib and 3.5 GB with it.
- Disk C has 104 GB free. None of my processes are still running.
- I ran 441 true lemmas and 78 false statements (88 + 100 arena laws, 50 "what a made function does" lemmas, 42 mutated false ones). The Bool form has 238 true lemmas. The BitVec 64 form has 203 true lemmas, each one law for all 6-variable functions.

**Q1: Lean speed**

| Check | Pass line | Result | Verdict |
|---|---|---|---|
| Lemmas per hour, 1 process | >= 1,000 | 10,000 to 40,000 in batches: decide 25,000, bv_decide 14,000, the 1,081-law store 39,600. One lemma per fresh process costs 4 s (about 900 per hour). | PASS, only in batches |
| True lemmas proven | >= 95% | 441 of 441. decide proves all Bool laws. bv_decide proves all BitVec laws. | PASS |
| False statements accepted | exactly 0 | 0 of 78, under every tactic | PASS |
| Memory | <= 4 GB | 0.8 GB (3.5 GB with Mathlib) | PASS |

- **Tier 0 (exact bit check):** 55 microseconds per law, about 65 million per hour. PASS.
- **Tier 1 (SAT):** cadical runs at 110 ms per law (one process per law), about 33,000 per hour. That is below the 100,000 line. I did not measure an in-process SAT call. Z3 and cvc5 are not installed, so I used cadical, which ships with the Lean toolchain.
- **Per-tactic results:** omega proves 0 of these laws (no numbers in them). bv_decide fails on 31 Bool "if ... then ..." function claims. native_decide on BitVec 64 was not run because it would loop over 2^64 cases. decide on BitVec gives up after about 7 s each when uncapped, so I capped it.

**Mathlib extra (reported separately)**
- I added norm_num, aesop, simp_all and tauto.
- For Bool laws Mathlib adds nothing. decide, simp, norm_num and simp_all all prove 238 of 238.
- For BitVec laws simp goes from 26 to 30, norm_num proves 29 and aesop 53. Only bv_decide proves all 203, and it is in plain Lean.
- The cost is high. The first Mathlib start took 13 minutes cold, then about 60 s for one lemma in a fresh process (4 s without Mathlib), and 3.5 GB RAM.
- Zero false statements were accepted.

**Q2: tactic picker**
- This FAILS the +20 line against the best fixed order.
- First-try success on held-out lemmas: picker 99.7%, best fixed order 100%, shuffled control 97.5%, declared order (decide first) 54%.
- The test is at its ceiling: decide, simp and native_decide never fail on Bool, and bv_decide never fails on BitVec.
- Against the declared order the picker wins by 46 points and 5 times in time (0.10 s against 0.51 s per lemma).

**Q3: proven store and shrinking** (t4 test, 5,000 programs, 60 states, slack +1, paired)
- **Textbook alone:** 92.2%.
- **Textbook plus the 1,081 Lean-proven rules:** 96.4%, which is +4.2 (±0.6) over textbook. This clears the first half of the pass line.
- **Textbook plus 1,000 random true rules:** 97.3 to 98.2%. The proven store loses to them by 1.7 (±0.5), so this FAILS the second half of the pass line.
- **Lean filtered nothing:** every rule was true, so Lean adds safety, not better rules.
- **Only at 88 rules:** the discovered set beats 88 random rules from all true rules by +3.1. It does not beat 88 random rules from the size <= 12 pool (+2.5).
- I do not know how the arena ordered D1000, the rule file I used as the store.

**Q4: plain-words lists for 20 machine-made functions** (q4/q4_list.txt)
- PASS in the toy world, with 0 wrong in 107 laws and 19 twin differences.
- I re-evaluated every law and twin on all 64 rows with separate code, and Lean agreed with the exact truth on all 211 statements.
- I also followed 3 functions by hand, and they were true.
- 19 of 20 functions have a nearest twin. That is the closest function in the table of the same or smaller size, with the difference stated as a simple condition like "exactly when (a & (d & f))".
- The lists average 5.4 laws per function.
- The line "all inputs equal gives that value" is weak. I did not test whether the lists help a human, and the earlier pd report already showed twin differences do not predict taste.

**What Lean cannot do here**
- Real JS functions need a JS meaning written in Lean, which is not built. This is the boolean toy world only.
- Proof-soil showed solver goals do not repeat across libraries.
- Lean proves two things are equal, but it does not choose which law is useful.
- Not tested: bigger worlds with 8 or more variables, where bv_decide may be much slower.

**3 best next ideas** (proposals, untested)
1. Go where exhaustive check breaks, at 20 or more variables or 32-bit laws. There SAT or bv_decide becomes the gate, so measure it against plain SAT.
2. Keep Lean proofs as the reason for a rule, and ask for a proof of a twin's exact difference. Test this on a harder lemma family where tactics differ, so a picker can matter.
3. Choose shrink rules by how often they fire. Random true rules already give about +6, so this is a cheap test on the same 5,000 programs.

**Drop this line if** at 20 or more variables or on real code Lean takes minutes per law or fails often. Then Lean stays a rare final check, not part of a fast loop.

**Files are in** C:\Users\ilver\Desktop\AI\fork_az\guided\lean1\:
- REPORT.md
- PASS_LINES.md
- matrix_std.json
- matrix_math.json
- proven_store.txt
- q3/
- q4/q4_list.txt
