time: 2026-12-10T12:20:06.998Z
source: agent-ae4645bb5da9f5ce8.jsonl
(helper output, saved verbatim; not owner text)

# LIFT2 report

The tool refused to write REPORT.md ("subagents return findings as text"), so this message is the full report. Everything is in `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\`. I wrote the pass lines first, in PASS_LINES.md. Checkpoints are in progress.md, and milestones are added to fork_az/MASTER.md section 6. Nothing outside lift2 was changed, apart from the MASTER.md lines. No processes are left running. I finished at 13:19 by `date`, inside the time box.

## Verdicts

| Line | What | Result | Verdict |
|---|---|---|---|
| A1 | My regex engine gives the same answer as real JS regex | 0 wrong in 3,596,943 checks. Supports 3,297 of 3,669 store regexes (89.9%) | PASS |
| A2 | No wrong "unchanged" proofs | 0 wrong in 506 proved rows (each was re-run) | PASS |
| A3 | Project test: at least 83% of mutations agree | 54 of 156 = 34.6% | FAIL |
| B1 | Lifted AND exact on at least 80% of functions | 9,020 of 10,109 = 89.2% (LIFT1 69.3%) | PASS |
| C1 | Traces arm rebuilds at least 70% | 25 of 210 = 11.9% | FAIL |
| C2 | Time grows linearly, not exponentially | Linear has the best AIC, exponential the worst. Size 90 reached, but only 3 solved functions are above 40 nodes | PASS (by the written line; weak evidence) |
| C3 | Size ≥15: traces solve at least 3x as many as end-only | Bigger sample: 7 vs 4 = 1.75x. Official sample: 3 vs 0 | FAIL (I count the bigger sample; 3 vs 0 is too few) |
| C4 | Count different-and-shorter rebuilds | 20 of 51 in the bigger sample; 7 of 25 in the official one | (count only) |

## A. Regex

- **A1.** I built a new engine (rx.js) that turns a regex into an automaton.
  - Unsupported: u flag 222, complex lookaround 64, backreferences 53, big counts 23, y flag 6.
  - I found 1 disagreement while building, a `^` inside a lookahead. I fixed it.
- **A3.** case-switcher-js plus 5 more packages, 156 mutations:

| Package | Mutations | Agree | Real changes found that the 680-input run missed |
|---|---|---|---|
| case-switcher-js | 18 | 13 | 11 |
| @lacspace/case | 31 | 13 | 42 |
| @malwayson/humanize-number | 8 | 4 | 0 |
| @polarise/pathwash | 34 | 8 | 18 |
| str-case-converter | 40 | 16 | 10 |
| @wessberg/color | 25 | 0 | 30 |
| **All** | **156** | **54 (34.6%)** | **111** |

- **Regex vs other mutations:** regex mutations agree 33 of 65 (50.8%); the other mutations agree 21 of 91 (23.1%).
- **The 111 extra changes are all confirmed.** On each witness, the original IR and the real code gave the same output, 111 of 111.
- **Why A3 fails.** Mostly the system answers "unknown" when it cannot prove "unchanged". This happens when a helper change never reaches a caller's output. Examples:
  - a g-flag change on a match whose result is only used as true/false;
  - a regex passed into another function;
  - trim changed to trimStart before split.

  Proving these needs reasoning across the caller code. In 127 rows, the system said "unknown" where running found a change.
- **Package swap.** I dropped change-case-legacy because its runs hung for more than 10 minutes, twice. @wessberg/color replaced it.

## B. Coverage

- **New lifting rules:**
  - mutable variables (module variables and variables changed inside closures), with a retry mode;
  - `this` functions;
  - classes: fields, get/set, static, extends including Error, and super;
  - `new` of user classes;
  - module setup statements;
  - pre-declared frames for hoisted functions.
- **Bug fixed:** I added the missing `objrest` op, which was a LIFT1 bug.
- **Results:**
  - On the 1,802 usable functions: 95.5% exact.
  - Lifted but wrong on stored inputs: 192 (1.9%; LIFT1 had 77). Wrong on fresh inputs: 8.
  - Not lifted, main reasons: require 137, async 112, `this` outside a class 97, finally 60.

## C. Understand by rebuilding

- **Setup.**
  - The body is hidden. The solver gets the inputs and outputs on 480 stored inputs, plus traces of the middle values.
  - Constants come only from other packages, or are read from the traces.
  - The budget is 4 seconds per arm.
  - Each rebuild is checked on 480 stored + 200 fresh + 600 adversarial inputs, against the original IR and the real code.
- **New in rebuild2.js:**
  - callbacks, with each call traced as its own case;
  - plain objects;
  - "solve for the constant": x*k, x+k, and string prefix/suffix (finds 1296 or 2628000000 directly);
  - Math and other globals usable as constants;
  - a faster search order.
- **Scope.** The engine can handle only 982 of 2,500 random exact functions (39%). The rest:

| Reason | Count |
|---|---|
| Refers to module objects or classes | 907 |
| Loops | 189 |
| Calls to non-global functions | 155 |

- **Official run v4.** 210 functions, 30 per size bin. Out of scope counts as FAIL.

| Size (nodes) | n | In scope | Traces | Every 2nd value | End only |
|---|---|---|---|---|---|
| 1-5 | 30 | 14 | 10 | 10 | 10 |
| 6-10 | 30 | 20 | 11 | 5 | 3 |
| 11-20 | 30 | 18 | 3 | 1 | 0 |
| 21-40 | 30 | 20 | 0 | 0 | 0 |
| 41-80 | 30 | 8 | 1 | 1 | 0 |
| 81-160 | 30 | 5 | 0 | 0 | 0 |
| 161-400 | 30 | 0 | 0 | 0 | 0 |
| **All** | **210** | **85** | **25 (11.9%)** | **17 (8.1%)** | **13 (6.2%)** |

- **In-scope run v3.** 193 functions, in scope only, used for the time curve:
  - Traces 51 (26.4%), every-2nd 39, end-only 32.
  - Size 1-5: 80%. Size 6-10: 50%. Size 11-20: 20%. Above 20: 5% or less.
- **Why big functions fail.** One missing part kills the whole rebuild. The parts that fail most:
  - the function's own regex inside replace/test/match/split (own-package constants are not given, by the rules);
  - objects;
  - Date.

  The traces arm solved 21% of all parts in v3.
- **Time.** For solved functions, time grows linearly with size; exponential is the worst fit. The power exponent against the number of parts is 1.26. But the solve rate collapses with size, so the real limit is "cannot find the part", not "search too slow".
- **Different and shorter.** Examples that pass the full check:
  - split/join became replace(/_/g);
  - Math.pow became `**`;
  - an `${x}` wrapper was dropped;
  - `n + (n===1 ? 'er' : 'e')` became `n + 'e'`.

  The last two are only correct because all inputs are strings.
- **The check works.** It caught 10 wrong rebuilds in v3. Example: Math.trunc rebuilt as Math.floor passed the stored inputs and failed on negative numbers in the adversarial set.
- **Engine bug, not fixed.** 8 of 193 functions in v3 crash ("Cannot convert a Symbol value to a string"). They are counted as FAIL.

## Hand-written parts

| Part | Hand-written content |
|---|---|
| Lifter | About 15 lowering rules (cells, this, class, super, new, module setup) |
| Regex engine | parse, NFA, product search, single-char lookaround, case folding |
| Proof rules | Same automaton + same flags; capture-group condition; g-flag ignore rules; 1 law (replace vs replaceAll) |
| Mutation kinds | LIFT1's plus 3 regex kinds (re-i, re-alt, re-opt) |
| Rebuild solver forms | alias, if/and/or, object, solve-for-constant, one-op search |
| Learned from the corpus | The op list and constants. The thresholds (95%/5%, at most 150 strings/regexes, 25 numbers, 12 globals) are hand-set |
| Trace constants | readConsts rules |

## Files

- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\PASS_LINES.md`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\progress.md`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\rx.js`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\lift.js`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\ireval.js`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\project4.js`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\an5.py`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\rebuild2.js`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\step6.py`
- `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\an6.py`
- Results:
  - `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\out\proj_*_full_v4.json`
  - `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\out\projextra_full_v4.json`
  - `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\out\c_res_v3.jsonl`
  - `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\out\c_res_v4.jsonl`
  - `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\out\c_real_v3.jsonl`
  - `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\out\c_real_v4.jsonl`
  - `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\out\c_rows_v3.pkl`
  - `C:\Users\ilver\Desktop\AI\fork_az\guided\lift2\out\c_rows_v4.pkl`

## Next steps (proposals, untested)

1. Reason across callers, so "unchanged" can be proved when a change never reaches any caller's output. This is the main A3 gap.
2. Rebuild loops and module objects. That is 61% of functions the rebuild engine cannot touch yet.
3. Infer a regex from trace examples, the main C miss.
