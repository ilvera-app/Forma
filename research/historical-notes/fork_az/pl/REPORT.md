# PL report: semantic diff tool (2026-12-06). Everything here is a PROPOSAL, measured once.

## One line
The tool works as a describer (true sentences, small examples, no false alarms on itself), but it finds a difference in 45.9% of the 1,012 real pairs, just UNDER the 46.8% line (FAIL), and the "fix handles more cases" idea does NOT tell which side is the fix (47%, coin flip). Longer = fix stays the better rule.

## What it does (files in fork_az/pl/)
1. Runs two versions on the same inputs (E6 breaker stream, same sandbox: node --permission, no writes, no child process, empty environment, no network, Idle priority, 2 processes). It keeps going after the first difference and collects up to 800 differing inputs.
2. Sorts every tried input by features (empty, only spaces, new line, non-English characters, number-like text, long, null-like word, zero/negative/NaN, empty/nested array, object with key "x" ...). Picks up to 6 classes by greedy cover (new differences covered x share of tried inputs that differ).
3. Shrinks one example per class (cut text, drop array items and keys, simpler numbers) while the class and the kind of difference stay the same. Each shrunk example is re-confirmed on fresh copies.
4. Writes one sentence by fixed templates (describe.py, no model). Verdict: identical on everything tried / differs only on stated classes (under 20% of tried inputs differ) / differs broadly.
Pass lines were written first: PASS_LINES.md. Code: harness_pl.js, run_pl.py, describe.py, analyze_pl.py. Raw: pl_out.jsonl. Numbers: results_summary.txt.

## Example sentences (real output)
- querystringify: "When the first argument is true or false, e.g. f(true, "a"), the old version returns "a" and the new version returns ""." (change: new returns "" when there are no pairs)
- p-limit: "When the input is true or false (always), e.g. f(true), the old version returns a promise and the new version throws a TypeError." (change: reject became throw)
- sisteransi: "When the second argument is null, e.g. f(1, null), the old returns "[2G" and the new returns "[1;2H"." (change: `!y` became `y === undefined`)
- suncalc: "When the first argument is a text that looks like a number ... the old returns {set: a date}, the new returns {set, transit, lowerTransit}."
- twin (path-browserify vs another extname): "When the input is a text with punctuation, e.g. f("/."), the second version returns "." and the first returns ""."

## Results
| line | pass line | got | result |
|---|---|---|---|
| F1 find rate, 1,012 real pairs | >= 46.8% | **465 = 45.9%** | **FAIL** (0.9 point under) |
| (union with old generic probes, E6 was 48.1%) | report | 482 = 47.6% | below E6 |
| F2 tool on a function against itself | 0 false differences | 0 of 97 loaded | PASS |
| F3 random unrelated pairs | >= 95% differ | 93 of 95 loaded = 97.9% | PASS |
| M1 shrunk example size | median <= 12 chars AND <= 50% of before | median 6 chars (80% <= 12); ratio 1.00 | size part PASS, ratio part **FAIL** |
| M2 a shorter differing text exists | <= 10% | 1 of 46 = 2.2% | PASS |
| H1 descriptions true (40, one reader) | >= 36 | 40 of 40 | PASS (weak: reader = author) |
| H2 descriptions useful (40) | >= 30 | 35 of 40 | PASS (weak) |
| K1 "handles more" beats longer = fix | +3 points over longer on same pairs, above control, >= 100 pairs | 47.3% (165 pairs), longer on same pairs 81.8% | **FAIL** |

Notes, not rounded:
- F1: 25 of the 1,012 jobs gave no result (17 timeouts, 7 no output, 1 load error). The PC was busy with other jobs (timeouts count as "not found"). I did not re-run them. E6 got 474 alone; tool alone 465: it found 7 that E6 did not and missed 16 that E6 found (time limits differ run to run). 522 pairs were "identical on everything tried" (this is NOT proof they are the same: 26 are provably identical text; the rest need inputs I could not guess).
- M1 ratio: I picked the smallest recorded differing input as the start of shrinking, so it is already tiny; shrink almost never had work left. The test was badly designed, so the ratio line is a fail by my own rule and not a real finding about the shrinker. Sizes are real: median example `f("")`-like, 6 characters.
- Verdicts on the pairs that loaded: identical 522, differs only on stated classes 307, differs broadly 158. Twins (95 loaded): identical 9, classes 52, broadly 34. Random pairs: broadly 91 of 95.
- Classes per pair with a difference: median 2 (1 class: 184 pairs; the cap of 6: 91 pairs).

## Twins (T1, measurement only)
100 twin pairs (different packages, different text, same output on all 450 old probes; 5 failed to load). The tool finds a difference in **86 of 95 = 90.5%**. So "same behaviour" by the old 450 probes is mostly NOT same: the twins differ on wrong-type input (throw vs value), empty/odd input, and options. Only 9 look identical on all my inputs.

## Taste: do fixes "handle more cases"?
Class count over real pairs with a difference (1,303 classes): fix handles more (parent throws/undefined, fix returns a value) in 208 classes; parent handles more in 224. No lean toward the fix. As a side-predictor: it answers on 165 of 465 pairs, picks the fix 47.3% (CI 37-57%, shuffled control 42-58%). Input-count version: 46.5%. Longer = fix on all 988 non-tied pairs: 76.5% (CI 72-81%); on the same 165 pairs 81.8%. Swap-label control gives 52.7% = 100 - 47.3 (consistent). On random pairs the predictor agrees with "first is longer" in 35 of 75, i.e. no length link either. The fix in these repos often ADDS a feature or an option, or makes the code throw on bad input on purpose, so "handles more" is not what a fix looks like. Longer = fix stays the stronger weak rule; mixing the two is worse (69-71%).

## Honest limits
- Differences found depend on the E6 input generator; "identical" means "none found".
- Output text is cut at 120 characters, so some sentences say the two sides return the "same-looking" thing (5 of 40 in the hand check). A fix: show where the outputs first differ.
- Hand check: one reader, who is also the builder. The 40 sentences were also true by construction (they print recorded outputs); the real question was usefulness.
- Pair "fix" label is noisy (some "fixes" are features or rewrites).
- Sentence grammar is rough in places.
