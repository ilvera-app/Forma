time: 2026-12-10T09:21:07.920Z
source: agent-acb51264ed25571a8.jsonl
(helper output, saved verbatim; not owner text)

## LIFT1: final report

Everything is in `C:\Users\ilver\Desktop\AI\fork_az\guided\lift1\`. Logs and data are in `out\`, and checkpoints are in `progress.md`. The pass lines were written to `PASS_LINES.md` before any results. The REPORT.md write was refused, so this message is the full report. MASTER.md section 6 got three milestone lines.

### Verdicts

| Line | What it asks | Result | Verdict |
|---|---|---|---|
| L1 | ≥50% of the 1,802 usable units lifted AND exact | **1,482 / 1,802 = 82.2%** exact on 480 stored + 200 fresh inputs. Over all 10,109 functions: 7,009 = 69.3%. | **PASS** |
| N1 | ≥10% of exact functions get a verified cheaper form | **26.9%** with a real meaning-level rewrite, valid for every input. **33.3%** if the input is assumed to be a string. 0 of 7,009 changed behaviour. | **PASS**, but see note 1 |
| T1 | Normal-form twins are never wrong; no false twin is ever merged | Lifted / built-in rewrites / clean learned rules: 0 wrong. With the raw learned rules: **15 wrong merges** in string mode, now fixed (note 2). | **PASS after a fix**; it failed once |
| G1 | Merges rise for ≥3 rounds, pruning ≥2×, exponential fit | Pruning grows (×1.85 per round), but merges on real code stop (note 3). | **FAIL** |
| P1 | Changes derived from the code equal the changes found by running | string-conv 3/3. case-switcher-js 1/9 (regex changes cannot be proved). | **FAIL** (4 of 12) |

### Step 1: lifting real code
- **Usable units:** 82.2% exact. 9 give wrong output on stored inputs. 6 fail one fresh input, all because our evaluator ran out of steps on huge numbers.
- **All 10,109 functions:** 69.3% exact.
- **Why the rest are not lifted (top reasons):**
  - `new` of a non-built-in class: 902
  - module-level setup that assigns: 848
  - assignment inside an expression: 326
  - other module assignments: 133
  - `require`: 100
  - `this`: 89
  - `class`: 79
- **Safety:** the evaluator never runs third-party code. Real code ran only under `node --permission`, with no writes, no child processes, a cleared environment and no network.

### Step 2: rewrite to cheaper forms (verified end-to-end on 680 inputs)
- **Broken programs:** 0 of 7,009. One normaliser bug first broke 8.5% of programs; the check caught it and it was fixed.
- **"Cheaper" overall:** 67.4%. Most of this only removes overhead from my own lifter, so it is not counted as a win.
- **Real meaning rewrites:** 26.9% (all inputs) / 33.3% (string input).
- **Fewer steps:** 31.1% / 37.9% need fewer evaluator steps, median 0.82× / 0.79×. These are our evaluator's steps, **not real JS time**.
- **Note 1, learned rules alone:** they make only **8.7%** of functions cheaper (median −2%), and never costlier.
  - The rule that fires most is `'' + x → x` (625 functions), which mostly cleans up my own template-literal lowering.
  - Rules that fire and are truly semantic include `x.length===0 → !x` and `indexOf(y)===-1 → !includes(y)`.
  - Rules from rounds 6-7 added nothing on real code: the results with them are the same as with round-5 rules.
- **Ordered rewriting added:** a rule now fires only if it makes the program smaller by (size, cost, text). Before this, commuting rules flipped terms back and forth up to 23,834 times.

### Step 3: twins
CONF2 data: 607 classes, including all 207 false-twin classes; 2,810 units were lifted.

| | Normal-form groups | Proven twin pairs | Of 26,357 sampled pairs | Wrong |
|---|---|---|---|---|
| Lifted only | 2,412 | 886 | 3.4% | 0 |
| + rewrites | 2,349 | 1,105 | 4.2% | 0 |
| + string input | 2,272 | 1,530 | 5.8% | 0 |

- **Proving twins:** derivation is safe, but it proves only 4-6% of the twins that sampling claims.
- **Catching false twins — the strongest result.** I searched for inputs that tell two functions apart, using constants read from both programs. Every hit was re-run on the real code.
  - **Main set:** **231 of the 346 "twin" pairs** that agreed on all 680 inputs really differ (43 of 77 groups). All 231 were confirmed on the real code. Example: `strkit:center` vs `mazey:convertHttpToHttps` on input `"http:"`.
  - **CONF2 known false twins:** caught 127 / 600 pairs (21%).
  - **CONF2 control classes:** 7 real differences, 6 of them missed by the 2,345-input pool.
  - **Not confirmed:** 16 differences found by the evaluator did not show on the real code. Those CONF units were never checked for exactness.

### Step 4: rule learning by rounds
| Round | Rules (cumulative) | Terms enumerated / all terms | CPU |
|---|---|---|---|
| 3 | 42 | 212 / 279 | 0.8 s |
| 4 | 172 | 825 / 2,135 | 3.3 s |
| 5 | 773 | 3,796 / 18,033 | 30 s |
| 6 | 4,348 | 18,533 / 154,125 | 443 s |
| 7 (partial, 30 min cap) | 8,323 | 36,929 / 1.36 M | 1,322 s |

- **Fits:**
  - Rules: exponential (R² 0.99), ×4.7 per round.
  - Pruning ratio: exponential (R² 0.997), ×1.85 per round.
  - CPU: exponential, ×8.3 per round.
  - **Real-code twin merges (string mode):** 1,504 → 1,504 → 1,504 → 1,507 → 1,520 → 1,530 → 1,531 → 1,531. A log curve fits best (R² 0.95) and the exponential fit is bad (0.36). In all-inputs mode they stay flat at 1,105. On the main set: 0 merges every round.
  - So rules and pruning compound, but **gains on real code do not**.
- **Note 2, bad rules:**
  - A wider check found **515 of the 8,323 learned rules (6.2%) wrong**. The new check adds Greek sigma, ligatures, titlecase letters and 4,000 random wide strings.
  - Most are case-mapping rules from rounds 6-7, for example `x.charAt(0).toLowerCase()+x.slice(1).toLowerCase() → x.toLowerCase()`. It breaks on "ΑΣ" because of the final sigma.
  - One such rule wrongly merged `lower` with `lowerCase` (15 wrong pairs).
  - With the clean set (7,808 rules) there are 0 wrong merges and 0 broken programs.
  - **Lesson:** a small check domain lets wrong rules through. Every rule needs a wider adversarial check before use.

### Step 5: project test
- **string-conv** (16 functions): 3/3 helper changes were derived exactly in string mode. In all-inputs mode it is 2/3, because one changed error message is unreachable for string inputs.
- **case-switcher-js** (12 functions, a helper used by 11): 1/9 exact. There is no regex reasoning, so the 8 regex changes stay "unknown", and witness inputs did not cover them.
- **But:** derivation found **3 real caller changes (A-Z → A-Y) that running all 680 inputs missed.**

### Hand-written parts
- 45 lifter lowering rules plus ~25 IR op names
- the list of allowed globals
- 16 built-in rewrite rules
- the type table for string and array methods
- the learner's grammar (35 ops + leaves)
- the check domains
- 6 mutation kinds

The 7,808 learned rules are the only learned part.

### What this means
Reading real code into our own form works: 82% of usable units, against 2.7% by building from examples. It is safe to transform, and **it catches false twins that sampling cannot**. The learned rules grow fast, but they help real code very little and need a wider check.

**Proposal (not tested):** use the IR mainly for finding difference inputs and proving equality, with targeted search per function instead of blind rule enumeration, and add regex reasoning for P1.

### Running jobs
None. All are finished or stopped.
