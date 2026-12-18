time: 2026-12-09T04:51:25.633Z
source: agent-a3cd2aa2c6904c8d9.jsonl
(helper output, saved verbatim; not owner text)

CONF2 is finished and it fails the main line. The report is at C:\Users\ilver\Desktop\AI\fork_az\guided\conf2\REPORT.md, and I appended a milestone line to MASTER.md section 6.

**Verdict:** choosing inputs by class kind does not reach 70% false-twin class recall at 10 inputs on unseen packages.

**Main line (D1):** kind-chosen cover finds 42.5% of the 207 false-twin classes at 10 inputs on leave-package-out, with false alarms of 0.7%. On leave-function-name-out it finds 68% (false alarms 1.1%). At 20 inputs it reaches 48% and 75%. The pass line needed 70% on leave-package-out, so D1 FAILS.

**Unit level (D2):** on the units PROVE1 missed, AUC is 0.775 and lift is 50.5%. The lines were 0.85 and 60%, so D2 FAILS. Belief alone is still better there (0.815, 58%).

**Gate test (D5):** not run, because D1 failed.

**Against the controls (D3), kind choice helps, so it is not dropped:**
- At k=10 on unseen packages (class recall at 10 inputs):

  | strategy | recall |
  |---|---|
  | kind-chosen cover (rule kinds) | 42.5% |
  | kind-blind cover, old + new string inputs | 33% |
  | kind-blind cover, old inputs only (the conf1 method) | 32% |
  | shuffled-kind control | 37% |
  | random inputs from the class's own kind bank | 31% |
  | random inputs from the old pool | 9% |

  Paired gain over kind-blind is +9.7 points [4.3, 14.0]. Over shuffled kinds it is +5.8 [1.0, 10.6]. Over random own-bank inputs it is +11.8 [5, 19].
- On unseen function names the gain over kind-blind is +8.2 [3.9, 12.6].
- The rule-based and learned kind classifiers give the same recall at k=10. In the by-eye check of 60 random classes, the rules gave a sensible kind for 48, a wrong one for 4 and none for 8.

**Typed inputs (a finding I decided on myself):**
- The 238 typed inputs (numbers, NaN, -0, sparse arrays, nested objects, Dates) split 43% of non-false-twin classes. New string inputs split 5.6% and the old pool 2.9%.
- With typed inputs allowed, recall looked like 79% at 10 inputs, but false alarms were 37%. That run fails the 5% line, so I dropped typed inputs from the main table and say so in the report.
- Those typed differences may be real hidden bugs that PROVE2 never labeled. I did not test that.

**Why recall stops at 42.5%:**
- The new URL and email banks do split isUrl, extractUrls and isEmail on specific strings (for example 'http:///' and 'a@b.c'), but those classes are still missed. There are only 11 URL, 4 email and 31 token false-twin classes, so too few to learn from in the strict split.
- Even the whole own-kind string bank splits only 64% of URL classes, 25% of email, 74% of token and 44% of num.
- Missed at k=10: extractUrls, isJWT, isUrl, isEmail, isPort, isNumeric, isPalindrome, stripHtml, unescape.
- Caught at k=10: alternateCase1, reverse, fromCodePoint, md5, titleCase, escapeHtml.

**Limits:**
- I wrote the banks after reading conf1's list of missed classes, so they are tuned to those families. The folds test the selection, not the bank design.
- One seed. Intervals are over classes.
- 12 units were left out (slow, timed out or crashed).

Reused CONF1's raw outputs on the 2,345 old inputs and did not rerun them. New outputs from all 6,110 units on the 1,339 new inputs are cached in work2/res_0.jsonl and work2/res_1.jsonl.

Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\conf2:
- PASS_LINES.md (written before any result)
- REPORT.md
- banks.py, runner4.js, pool2.py, kinds.py
- evlib.py, ev.py, evb.py, ev2.py, diag.py
- work2/ev.log, work2/evb.log, work2/ev2.log

Nothing outside conf2 and the MASTER.md line was changed, and disk C has 90 GB free.
