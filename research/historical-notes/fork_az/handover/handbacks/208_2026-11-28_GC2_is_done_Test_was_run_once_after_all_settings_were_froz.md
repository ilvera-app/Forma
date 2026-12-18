time: 2026-11-28T07:00:01.687Z
source: agent-aedf563839034bbe3.jsonl
(helper output, saved verbatim; not owner text)

GC2 is done. Test was run once, after all settings were frozen. Full write-up: C:\Users\ilver\Desktop\AI\gc2\REPORT.md. Pass lines (written before any dev or test number): C:\Users\ilver\Desktop\AI\gc2\PASS_LINES.md.

**Short answer**
- **T3:** the learned proposer (c) did not beat the hand heuristic (b). b already scores 1.000 on test at 1000 calls, because every trap constant is written in the code text. No AI is needed for T3.
- **T4:** better inputs do not help: a, b and c all score about 0.50. What works is a learned guess of the intended code, the "c-twin" arm: **0.864 ± 0.042 on test at 200 calls**, against b's 0.485. That is +0.38, paired SE 0.067, so 5.6 SE. It uses about 14 node calls per item.

**How c-twin works.** It makes small edits of the shown code that undo common slips (swap an operator, ±1 on a number, swap the two sides of `? :`, add or drop `!`, swap a method). Each edited version is called a "twin". A twin is kept only if it still gives all 3 example outputs. Then a frozen Qwen2.5-Coder-0.5B scores how much more likely each twin's text is than the shown text (delta). The twin with the highest delta above a threshold is tried, and the loop searches for an input where shown and twin differ. The threshold (one number per budget) is the only thing fit on train. The private original is never run during search.

**Test results** (bm1 grade.py; ± = binomial SE; T3 n=128, T4 n=66)

| arm | @50 | @200 | @1000 | wrong-claimed @200 |
|---|---|---|---|---|
| T3 a random | 0.875±0.029 | 0.922±0.024 | 0.930±0.023 | 10 said "same" wrongly |
| T3 b hand (TRANSLATOR) | 0.969±0.015 | 0.984±0.011 | 1.000±0.000 | 2 |
| T3 c learned (WITH-AI) | 0.938±0.021 | 0.992±0.008 | 0.992±0.008 | 1 |
| T4 a random, crash/NaN check | 0.500±0.062 | 0.500±0.062 | 0.500±0.062 | 27 no-bug / 6 bug |
| T4 b hand, crash/NaN check (TRANSLATOR) | 0.500±0.062 | 0.485±0.062 | 0.485±0.062 | 23 / 11 |
| T4 c learned inputs, crash/NaN check | 0.485±0.062 | 0.485±0.062 | 0.485±0.062 | 24 / 10 |
| T4 twins, no learning (TRANSLATOR) | 0.500±0.062 | 0.500±0.062 | 0.470±0.061 | 6 / 27 |
| **T4 c-twin, learned (WITH-AI)** | **0.773±0.052** | **0.864±0.042** | **0.879±0.040** | 6 / 3 |

- **Dev** (T3 n=70, T4 n=34):
  - T3: every arm is 0.97–1.00 (dev has no trap items).
  - T4: a, b and c are 0.44–0.53; twins without learning 0.35–0.41; c-twin 0.853 / 0.941 / 0.941.
- **Paired gaps on test:**
  - T3 c − b: −0.031±0.019, +0.008±0.008, −0.008±0.008. No difference.
  - T3 b − a: +0.06 to +0.09, each more than 2 SE.
  - T4 c-twin − b: +0.273±0.082, +0.379±0.067, +0.394±0.068.
  - T4 c − b (inputs only): 0.
- **Wrong "different" claims in T3:** 0 in every arm, because every counterexample is checked before it is claimed.

**Score vs budget**
- T3: c saves no calls. At 50 calls it is slightly worse than b (not significant).
- T4: c-twin reaches 0.86 with about 14 calls on average. b uses 160–780 calls and stays at 0.49.

**Pass lines**
- L1, random at 200 reproduces bm1's 0.922: PASS (0.922 exactly).
- L2, c beats b by more than 2 SE:
  - T3: FAIL.
  - T4 learned inputs: FAIL.
  - T4 c-twin (the learned arm declared in PASS_LINES): PASS at all three budgets.
- L3, budget: T3 no saving; T4 c-twin far fewer calls.
- L4, wrong-claimed counted; T3 wrong "different" = 0: PASS.
- L5, test run once: PASS. One fix after the dev numbers: the "literal" input type in c used the wrong value list (a code bug I found by reading, not by score).
- L6, cases looked at: PASS.
  - I looked at 5 right and all wrong cases on T3 and T4 test; the grader agreed every time.
  - The only T3 miss at 200 is a trap where one function writes the constant as `(36+1)` and the other as `37`. It also needs a second argument below −37; b finds it by 1000 calls.
  - The 9 T4 misses at 200:
    - 6 bugs missed: in 5 the right twin scored low or did not exist; in 1 it was picked but no differing input turned up in 200 calls.
    - 1 wrong twin picked (wrong `||` place).
    - 2 false alarms.
- L7/L8 (rules): PASS. 2 threads, Idle priority, at most 2 processes, no GPU or network, nothing edited outside gc2/, no leftover processes.

**Limits**
- The T4 win comes almost entirely from a frozen pretrained code model's next-token head; bm1 train taught only one threshold. MODEL.md section 26 says to drop the donor's language-model head, so the owner should decide if this counts as our AI.
- Possible memory: the repos in T4 are public (entities, ms, polished, radix3 and others), so Qwen may simply remember the original code. Not tested; a fair test needs code the model cannot have seen.
- The twin list contains the original for 31 of 33 test bug items. Bugs that are not one small slip cannot be found this way. bm1 T4 has only planted one-edit bugs, which suits this method; real bugs will be harder.
- The code model takes about 15 s per item on CPU.

All files are in C:\Users\ilver\Desktop\AI\gc2\. The main scripts are t3.py, t4.py, twins.mjs, lm2.py and ev.js; out/ holds the answers and score files.
