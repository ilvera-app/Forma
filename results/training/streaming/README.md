# Continuous training pilot · 15 December 2026

**Restarts passed. Coding improvement failed. Keep the original and defer the eight-hour run.**

| Model | Passed out of 161 | Wrong previews | No preview | Passed harder checks on 16 shared cases |
|---|---:|---:|---:|---:|
| [Original](old.npz) | 40 | 27 | 94 | 7 |
| [Continuous student](student.npz) | 39 | 28 | 94 | 6 |
| [Same updates without teacher emphasis](random.npz) | 40 | 28 | 93 | 6 |

The [coding comparison](comparison.json) reproduced the original submissions exactly. The student changed 27 answers, gained two basic successes and lost three. The new successes were min_of_three and second_frequent. The lost ones were hexagonal_num, is_num_decagonal and coin_change. These are agreements with the basic replay. The stricter column uses only cases available for all three models. This is the existing local development replay, with 161 eligible requests out of 215.

**Next target.** Test whether the teacher can improve repair and investigation using actual training-only program failures. Keep the replay and its exposed examples out of training. Preserve the final test cohort for an independent comparison.

## The restart test

The [trainer](../../../studies/night.py) ran in three Python processes, with restarts at 968 and 1,936 updates. A second run used a single uninterrupted process. Each started from the same frozen shared model, using identical seeded schedules. Both ran on CPU and completed all 2,904 updates per track. The resumed training took 3 minutes 33 seconds from its first initialization record to its final export, including restart gaps.

**All six checkpoints matched the uninterrupted run exactly.** Each restored model had the same parameters, AdamW moments and step counters, teacher priorities and random state. The [verifier](../../../studies/restart_proof.py) reloaded the files, checked the exported predictions' weights and rejected all six intentionally truncated copies. [Saved evidence](restart-proof.json) · [Block audit](audit.json)

In the previous experiment a failed monitor test could cause the student to go back to the original. Now the next block always continues from the most recent committed state. Training errors update teacher priorities. The separate judge runs after the exports are frozen and can withhold promotion. It cannot rewind the student.

## Where learning transferred

Lower prediction error is better. These are squared probability errors averaged by group and area. First choices count the selected alternative matching the known outcome. The 1,429 generated decisions included only 981 sets with any correct alternative available. Several decisions can come from the same situation.

| Updates | State fingerprint | Generated error | Correct first choices | Separate development error |
|---:|---|---:|---:|---:|
| Original | — | 0.105184 | 318 | 0.126622 |
| 484 | 983733d4409d | 0.091567 | 351 | 0.125449 |
| 968 | 9dac1226b2cb | 0.088791 | 364 | 0.125552 |
| 1,452 | 8f50cd61ce73 | 0.086123 | 380 | 0.125513 |
| 1,936 | d4c8ec59c166 | 0.084805 | 396 | 0.125754 |
| 2,420 | 29eacc3286be | 0.082710 | 411 | 0.125494 |
| 2,904 | 96cc5c7e7741 | 0.081839 | 401 | 0.125777 |
| Equal-step control | — | 0.082550 | 396 | 0.125815 |

The [learning curve](curve.json) shows progress on newly generated examples from the same task family. The [additional first-choice measure](practice-choices.json) peaked before the end. Most improvement came from composing operations and recognizing behavior-preserving changes. Correct repair choices fell from 19 to 18. The final student was fixed in advance.

On 2,105 disjoint development groups, the student's average advantage over the original was 0.000845. Its 95% resampling interval ran from −0.000561 to +0.002328. The advantage over the control was also uncertain. Four areas regressed, including investigation and repair. [Judge report](validation.json) · [Protocol](../../../studies/CONTINUOUS.md)
