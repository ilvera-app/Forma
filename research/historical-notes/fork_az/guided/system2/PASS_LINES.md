# SYS2 pass lines (written 2026-12-08 BEFORE any SYS2 result number)
World: same as SYS1 (stored answers of 12,395 pieces on 631 pool inputs; judge = unseen test inputs, unchanged). NEW: a BATTERY = about 800 FRESH inputs (pd edge battery 254, grammar inputs, literal inputs taken from the pieces' sources, typed inputs), none of them in the 1,863 stored inputs. Every piece was RUN on it in the node sandbox (permission mode, no writes, no child processes, empty environment). So the breaker works on real new outputs, and the judge stays untouched (battery and judge are disjoint).
Simulated person: answers the target's exact output; wrong with 0/10/20%; "dont know" 10% on normal inputs; on NASTY battery inputs (not plain words/numbers) says "dont care/dont know" with probability dk_n (0, 0.3, 0.6). Main setting: noise 10%, dk 10%, dk_n 0.3. Also noise 0.
Setup: wish = target name words + 10 examples, up to 13 questions, then CHECK step (3-6 battery questions) as in SYS1 variants.
Operating point (pre-registered): wrong commits <= 5% of wishes (and <= 10% as second line). Measured with the gate learned on training wishes only (never on T1/T2/T3 wishes that are scored). 3 seeds. Intervals: bootstrap over libraries (paired where compared).
S1 (main): T1 success at wrong <= 5% (noise 10%/dk 10%/dk_n 0.3) >= 30.0%, lower 95% bound >= 25. SYS1 comparison: 16.9% (noise 0), 14.3% (noise 10%).
S2: T1 success at wrong <= 10% >= 34%, SYS1 line: 22.2-32.8.
S3: false-friend breaker alone (no gate), same settings: wrong commits among T1 <= 10% at success >= 36% (SYS1: 18.6% wrong at 40.4%).
S4: of the ~45 hard false-friend targets (a false friend fits all pool answers), >= 50% now NOT committed wrong (caught) with the breaker (SYS1: 0 by design) at success loss <= 3 points.
S5: removing the early stop: wrong commits fall by >= 3 points vs SYS1 default with interval below 0.
S6: honest nothing-fits: unsolvable T1 wishes (no allowed correct piece) -> "I do not know this yet" >= 90% at the S1 operating point; each is written to MISSING_KNOWLEDGE.md (file).
S7: leak test: delete the target's own label from the wish (name words dropped; label feeds only the name prior): success changes by <= 3 points and the story must not rely on it (reported; plus shuffled-answer control <= 2% success).
S8: T2 and T3 numbers reported at the same operating point (no line, just honest).
S9: each component (self-check, human check questions, early-stop removal, learned gate, battery) paired contribution reported; those with interval containing 0 are called "not proven".
Controls: shuffled human answers (other target) must give <= 2% success; battery columns of a random OTHER piece for the check (wrong battery) must give no wrong-commit gain.
Never round a failure into a pass. A fail is written as FAIL.
