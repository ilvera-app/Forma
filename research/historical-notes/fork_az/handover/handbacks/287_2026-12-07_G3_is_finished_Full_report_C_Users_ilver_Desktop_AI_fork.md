time: 2026-12-07T19:05:47.806Z
source: agent-ace57765a65e1a6a2.jsonl
(helper output, saved verbatim; not owner text)

G3 is finished. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\g3\REPORT.md. Pass lines: PASS_LINES.md, written before any result. I tested only a simulated human with made-up mistakes, never a real person.

VERDICT: The loop finds the right function 97-99% of the time up to 20% wrong answers and checks catch most wrong commits. But it needs about 12 questions (the line said 8), and it does not beat the random or fixed-list baselines by 2x. The negotiation baseline (J-A) is cheaper in question count, but it is fragile when the human errs. L1 and L4 fail; L2, L3, L5, L6, L7, L8 and the control pass.

SETUP
- Pool: night2/a pool, 3,343 text functions. I ran the pd edge battery (254 nasty inputs) on every pool function. 2,263 worked (1,080 timed out or failed to load and were dropped), giving 1,543 behaviour classes.
- Strong checker: 98% agreement on the 450 old probes and on the 254 edge inputs. Weak checker: J-A's 90% on the old probes.
- 1,037 functions (45.8%) have a strong twin in another package family. 300 of them were drawn as targets. The target's package family is removed from the library (group-held-out).
- Loop: a vague start from the function's name words (the data has no docs). One question at a time. It shows 2-3 outputs A/B/C with a plain-words difference, and the human picks. When the top 3 outputs cover under half of the probability, it asks an open "what should it give?" question instead. It commits at 90% confidence in a near-twin group, then asks 3 verification checks.
- Human model (all assumptions): 0/5/10/20% wrong answers, 10% "I don't know", "either is fine" half the time when the true output is not shown, and a taste stand-in. The taste stand-in means 30% of picks go to "the option that handles more inputs".
- Not done: I did not run the E6 breaker stream on the text pool (edge battery only). Units were not used.

HONEST HISTORY
- The first version (pick-only, commit on one class) gave 93% right and 19.9 questions with no noise. That already fails L1.
- I then added the open question and a near-twin commit rule after seeing that failure, on the same 300 targets. Pass lines were not changed. The v1.1 numbers below are therefore not a clean held-out test.

RESULTS (text pool, 300 targets, strong checker, 95% bootstrap over targets; questions include 3 checks)

| Who | Wrong answers | Right | Mean questions |
|---|---|---|---|
| Loop | 0% | 99.0% | 11.9 [11.0, 12.8] |
| Loop | 5% | 98.3% | 13.5 |
| Loop | 10% | 99.0% [97.7, 100] | 14.8 [13.7, 15.9] |
| Loop | 20% | 97.0% | 17.8 |
| Loop, taste stand-in (5% wrong) | 5% | 96.0% | 13.7 |
| Control (human always wrong) | 100% | 0% | |
| R random input | 0 / 10 / 20% | 96.3 / 93.0 / 89.0% | 22.4 / 24.6 / 26.2 |
| F fixed list | 0 / 10 / 20% | 95.7 / 91.3 / 86.7% | 22.4 / 23.6 / 24.5 |
| J-A negotiation (perfect judge) | 0 / 10 / 20% | 100 / 85 / 72.7% | 2.5-2.8 at every noise level |

- Wrong final answers by the loop: 1.0% at 10% noise, 3.0% at 20%.
- Of the 21 wrong first commits at 10% noise, the checks recovered 18 (86%).
- Open questions: the loop asks about 1.1-1.4 per session, and the first one is almost always open. A real human would have to type an exact output.
- 20% of sessions at 10% noise ran the full 25 loop questions. These are "returns the text almost unchanged" functions such as clamp, which few inputs can tell apart.

PASS LINES
- L1 FAIL: right 99% but 11.9 questions against the line of 8.
- L2 PASS: at 10% noise plus 10% "don't know", right 99%, 1.24x the noise-free questions (95% range 1.12-1.39), 1.0% wrong.
- L3 PASS: 86% of wrong first commits recovered.
- L4 FAIL: baseline cost divided by loop cost, counting a wrong ending as 40 questions, at 10% noise: R 1.66 [1.55, 1.78], F 1.62, J-A 0.55. R and F are about 1.4-1.9x across noise levels, not 2x.
- L5 PASS: the description start cuts questions by 14.2% [11.3, 17.0].
- L6 PASS: 96.0% right with the taste stand-in.
- L7 PASS: weak accepts 15,906 candidate classes against strong 4,470 over 400 targets. All 10 weak-only pairs I looked at were really different functions (weak_hand10.txt). This is the "clamp accepted by weak probes" problem J found, and the edge battery fixes it.
- Control PASS: 0% right.

J-A caveat: it uses far fewer questions, but its human must judge a whole proposed function. With noise one wrong "accept" ends it: 15% wrong at 10% noise, 27% at 20%. The loop is wrong 1-3%.

EXACT BOOLEAN WORLD (fork_az/work2/bool10.bin, 331,590 six-variable functions, 64 rows)
- The final verdict is an exact truth-table equality, which is a proof.
- Noise-free: 100% right, 24.6 questions (n=300).
- 5% wrong (n=300): 95.3% right, 4.7% wrong, right at the 5% line.
- 10% wrong (n=100): 97% right, 3% wrong, 46 questions = 1.87x noise-free. L8 passes, but with only 100 targets the wrong-rate range reaches 7%.
- 20% wrong (n=100): 89% right.
- Random rows need about 2.2x more questions than the loop.
- J-A: 15.6 questions noise-free, but only 19% right at 10% noise.
- Control: 0%.

Five plain-words example sessions (including a wrong first commit caught by the checks, and a wrong commit not caught at 20% noise) are in REPORT.md. The full text is in transcripts.txt.

LIMITS
- No real human: my code makes the mistakes, they are random and independent, and the machine knows the noise rate.
- The description is built from function names, which is generous.
- The library always contains a strong twin, so the "nothing fits" case is untested.
- "Right" means a 98% twin on 704 recorded inputs, not a proof.
- One seed per condition.
- Some baseline conditions were not run: F and R at 5% noise (partly), and the "no don't-know at 10% noise" and flat-start variants at 5/10/20% noise.
- The open question needs a typed exact output.

NEXT IDEAS
1. Make the first question not open: show the 3 likeliest outputs plus "something else, type it", and test a human who gives "roughly" outputs.
2. Combine J-A and the loop: propose a function with 3 example pairs and let the human say yes or no, falling back to questions. Test with biased, repeating mistakes.
3. Add real docs and the E6 breaker stream to the checker, and test on targets that may have no twin in the library.

DROP THIS LINE IF a real person cannot type outputs, or if the right-rate falls under 90% with realistic repeating mistakes.

FILES (all under C:\Users\ilver\Desktop\AI\fork_az\guided\g3\)
- REPORT.md, PASS_LINES.md, transcripts.txt
- analysis_final.txt, weak_hand10.txt
- Code: sim.py, main.py, boolsim.py, boolmain2.py, prep.py, run_edge.py, render.py, weak.py, analyze.py
- Results: res2.pkl, bres.pkl, bres2.pkl, res_v1_e0.pkl (first-version, noise-free run)
- Edge-battery output: edge_out.jsonl

Machine rules kept. My processes are ended. C has 105 GB free. Nothing outside the g3 folder was changed.
