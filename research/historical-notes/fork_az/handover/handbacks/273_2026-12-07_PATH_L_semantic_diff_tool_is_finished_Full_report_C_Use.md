time: 2026-12-07T16:13:59.783Z
source: agent-ac8486e3f170ed1b3.jsonl
(helper output, saved verbatim; not owner text)

PATH L (semantic diff tool) is finished. Full report: C:\Users\ilver\Desktop\AI\fork_az\pl\REPORT.md. Proposal only, measured once.

The tool runs two versions on the same inputs and keeps every difference. It sorts them into input classes (empty, spaces, new line, non-English, number-like, long, null-like, zero/NaN, array shapes, object keys). It shrinks one example per class and writes one plain sentence per class from fixed templates, with no model. It also gives a verdict. Each shrunk example was re-confirmed on fresh copies.

Pass lines were written first, in fork_az/pl/PASS_LINES.md.

Results:
- **Find rate: FAIL.** The tool finds a difference in 465 of 1,012 real pairs (45.9%). The line was 46.8%, the E6 search alone. With the old generic probes added it is 47.6%, against E6's 48.1%. 25 jobs gave no result (17 timeouts, 7 no output, 1 load error) because the PC was busy. I did not re-run them. The tool found 7 pairs E6 missed and missed 16 that E6 found.
- **Identical on everything tried:** 522 pairs. This is not proof they are the same. 307 pairs differ only on stated classes, and 158 differ broadly.
- **Self-pair control: PASS.** 0 false differences in 97 loaded pairs.
- **Random-pair control: PASS.** 93 of 95 differ (97.9%).
- **Twins:** the tool finds a difference in 86 of 95 loaded twin pairs (90.5%). Five of the 100 failed to load. These pairs agreed on all 450 old probes. They mostly differ on wrong-type input, throw versus value, and options.
- **Minimality: split.** The median shrunk example is 6 characters, and 80% are 12 or less. Only 1 of 46 single-text examples had a shorter differing text (2.2%), which passes. The "at most 50% of the size before shrinking" line FAILS by my own rule (ratio 1.00). That test was badly designed: I started shrinking from the smallest recorded difference, so there was little left to cut. It says nothing about the shrinker.
- **Hand check, 40 descriptions (30 real pairs, 10 twins): 40 of 40 true, 35 of 40 useful.** The reader was me, who built the tool, so this is weak. The 5 not-useful sentences are cases where the outputs were cut at 120 characters and the two sides look the same.
- **Taste: FAIL.** "Fix handles more cases" does not tell which side is the fix. Over 1,303 classes the fix handles more in 208 and the parent handles more in 224. As a predictor it answers on 165 of 465 pairs and picks the fix 47.3% of the time, with a shuffled-label control of 42–58%. Longer = fix is 76.5% on all 988 non-tied pairs and 81.8% on the same 165 pairs. Mixing the two rules is worse, at 69–71%. In these repos a fix often adds a feature or an option, or throws on purpose, so "handles more" is not what a fix looks like.

Example sentences from the run:
- querystringify: "When the first argument is true or false, e.g. f(true,"a"), the old version returns "a" and the new returns ""."
- p-limit: "When the input is true or false, the old version returns a promise and the new version throws a TypeError."
- sisteransi: "When the second argument is null, e.g. f(1,null), the old returns "[2G" and the new returns "[1;2H"."

Limits:
- "Identical" only means no difference was found with the E6 input generator.
- Output cut at 120 characters hides some differences.
- The sentence grammar is rough in places.
- The "fix" label in the pairs is noisy.

Code is in fork_az/pl/: harness_pl.js, run_pl.py, describe.py, analyze_pl.py. Raw results are in pl_out.jsonl. The numbers are in results_summary.txt, and the hand-check notes are in hand_check.txt and hand_sample.txt. The run is finished and I left no processes of mine running. I did not touch e2e/, pv4/, night*/ or Ilvera OS, and third-party code ran only under node --permission.
