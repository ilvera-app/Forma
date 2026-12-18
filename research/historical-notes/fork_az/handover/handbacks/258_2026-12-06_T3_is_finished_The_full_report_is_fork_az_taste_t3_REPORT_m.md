time: 2026-12-06T21:18:22.916Z
source: agent-aaa00ca5bcc562386.jsonl
(helper output, saved verbatim; not owner text)

T3 is finished. The full report is fork_az/taste/t3/REPORT.md. The pass lines were written first, in PASS_LINES.md. All early-kill checks passed.

**Verdict:** the best-next-question game works very well (B1 passes). Laws and relations did not beat examples (A2 and A3 fail). The same-behaviour clusters are mostly not truly the same (C fails).

**Setup:** the pool is 3,343 one-text-input functions in 2,128 behaviour classes. A class means identical output on all 450 text probes. 45% of the functions share a class with another function.

**A. What an intent needs to contain (300 targets × 10 random draws):**
- Examples narrow fast. The median number of functions still consistent is 39 after 1 example, 12 after 3, 4 after 8, and 2 after 12 or more. Only true twins remain from about 13 examples on.
- **A2 fails.** 3 examples plus 5 random laws leaves a median of 7. 8 examples leaves 4, and the line was ≤2. Per item, a law is worth much less than an example.
- Not a pass line: laws help the hard targets in the long tail. Mean wrong functions left is 57 for 3 examples plus 5 laws, against 101 for 8 examples.
- **A3 fails.** One relation to a random reference function gave a median of 11, against 9 for 4 examples.

**B. Question policies (246 targets, held out by package family, 60-question cap):**

| Policy | Mean questions until unique |
|---|---|
| Random | 19.4 |
| Max-disagreement | 2.59 |
| Weighted by prior | 2.79 |
| Fixed list of 60 | 7.93 |
| Shuffled control | 32.5 |

- **B1 passes.** Random over max-disagreement is 7.50, with a paired bootstrap 95% interval of 6.56 to 8.47. The line was ≥2.0 with lower bound ≥1.5.
- The shuffled control comes out at 0.60, so the test is not broken.
- **B2 fails.** The 90%-agreement ratio is 1.88 (1.68 to 2.11), under the 2.0 line. That metric is weak because a first guess already matches most inputs.
- The prior did not help: max-disagreement over weighted is 0.93 (0.86 to 1.01). The prior is the frequency of a behaviour across package families, not concept-group labels. Only 188 functions carry those labels.
- Even the fixed, non-adaptive list passes B1 at 2.45x.
- One input like `http://example.com ` splits the 2,128 classes into about 1,160 different answers.
- **Limits:** the target is always inside the pool, the answers are exact, and the pool is all text functions.

**C. Same output, written differently:**
- Of 10 hand-read clusters, 3 are SAME, 5 are CLOSE and 2 are DIFFERENT. The line was ≥8 SAME, so it fails.
- The CLOSE ones differ only at edges the probes miss: no-break space, bad percent codes, locale and Unicode.
- The DIFFERENT ones agree by accident on plain text. One is JSON against YAML.
- The check is one reader, with source cut at 600 characters. I did not rerun the pairs on new inputs.
- 281 classes hold more than one function, and 50 of those are trivial.

**3 best next ideas (untested):**
1. Pair-aimed questions: for the last remaining twins, search for an input that splits them, and ask that. This is the "what is the difference" part of taste.
2. Ask 2 best questions to get down to 20 or fewer candidates, then show their answers on one input and let the human pick.
3. Choose laws by information instead of at random, and test them on the tail targets where examples fail.

**What would make me drop this line:** if max-disagreement falls under 2x random when the pool is open or the human's answers are noisy, or if pair-aimed questions cannot separate the CLOSE twins.

Files are in C:\Users\ilver\Desktop\AI\fork_az\taste\t3\: REPORT.md, PASS_LINES.md, run.py, extra.py, partc.py, partc_samples.txt, res.json, B_res.pkl, cls.pkl. Nothing outside that folder was changed. I used one Python process, no downloads, no new third-party code run, no money or GPU, and Ilvera OS was not touched.
