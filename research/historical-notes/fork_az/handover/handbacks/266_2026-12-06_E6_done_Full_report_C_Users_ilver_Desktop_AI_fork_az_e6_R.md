time: 2026-12-06T21:40:00.140Z
source: agent-ad3afc0599a820f99.jsonl
(helper output, saved verbatim; not owner text)

E6 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\e6\REPORT.md

Answer in short:
- Shorter-wins does reward the bug on real pairs. Among the 1,012 pairs, with the old generic probes (26.6%, 269 separated; I reproduced it exactly), a shorter-wins rule picks the buggy parent in 53% of ALL pairs (function text, chars). By tokens 46%, AST nodes 45%, branches 30%. By whole extracted file it is 61% in chars.
- Among the 743 pairs the generic probes cannot separate, the parent is shorter in 72% (chars), 62% (tokens), 62% (nodes), 41% (branches).
- Among the 269 separable pairs, the parent is shorter in 81% (chars), 72% (tokens), 72% (nodes), 45% (branches).
- Stronger breaker: type-guessed inputs from how the code uses its parameters, objects built from the property names it reads, literals from the whole function and the changed lines, small exhaustive strings over the code's characters, a 70-value edge dictionary, repeat calls on the same copy, and mutation growth from inputs that give new outputs. That growth uses output novelty, not real branch coverage, because the inspector is blocked in the sandbox. Budget was 6 s and 50,000 inputs per pair. Third-party code ran only under node --permission (no writes, no child processes, empty environment, network blocked), at Idle priority, one process at a time.
- Result: generic probes plus the new search separate 487 of 1,012 = 48.1%. The new search alone gets 474 (46.8%). The pass line of 50% is MISSED, just under, and I did not tune after seeing the number. The kill line (under 40%) is not hit.
- Hand check of 20 random new separations: 20 of 20 are real behaviour differences that touch the changed code, with no noise. Many are the fix adding an option or feature, not only crashes or wrong answers.
- With this breaker, a shorter-wins rule still picks the bug in 36% of all pairs (chars; 31% tokens, 30% nodes, 20% branches), down from 53%.
- 26 pairs are provably unseparable (the extracted code is identical apart from comments and spaces). On the other 986 pairs the rate is 49.3%. One of those 26 was still marked separated, which may be a false hit that I did not check.
- Verdict: do not use the fork's elegance reward on real code with this judge. Allow shorter-wins only on small exhaustive domains, or after a stronger judge passes a new test.
- Caveats:
  - Only the 1,012 verified pairs were tested (34% of all pairs).
  - 13 timeouts, 3 no-output and 1 load failure are counted as not separated.
  - "Separated" means the versions differ, not that the fix is correct.

Files in C:\Users\ilver\Desktop\AI\fork_az\e6\: REPORT.md, hand.txt, e6_out.jsonl, sizes.json, g.json, hints.json, analyze.py, hints.js, harness_e6.js, run_e6.py. All my processes are stopped. Disk use is about 1 MB. e2e/, pv4/, Lean and Ilvera OS are untouched.
