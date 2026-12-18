time: 2026-12-11T15:14:02.839Z
source: agent-a3ad753518a687fd3.jsonl
(helper output, saved verbatim; not owner text)

The research is done. I wrote it to C:\Users\ilver\Desktop\AI\fork_az\guided\research3\COMPOUNDING.md. I ran no code, downloaded nothing, and did not repeat research2.

**Short answer**
- Almost every learning loop that reports numbers per round shows our shape: one big jump, then smaller steps, then flat.
- **rlCoP** (a prover that learns from its own proofs), test problems proved per round: 804, then 1,354, 1,519, 1,566, 1,595, 1,624. Flat from round 5 to round 10. Its guided search also runs 4x slower per step.
- **ENIGMA loop** (E prover): +35.8%, then +16.5, +4.2 and +1.9 points. The authors say the "highest improvement is achieved after the first learning". A bigger model at the end bought more than more rounds did.
- **Expert iteration in Lean** (Polu 2022):
  - It kept rising, but only as a straight line against log compute.
  - Proofs got shorter, from 4.8 to 4.0 steps.
  - At the same compute it beat search alone by a lot.
  - It stalled where the ladder of tasks had gaps. The authors call this "a lack of density".
- **Self-play is the clearest steady fall.** In Hex, each 10x more training removes about 15x of search per move. On log-log axes this is a straight line over the whole range tested. It keeps going because the opponent gets harder as the player improves.
- **DreamCoder:** "Library learning decreases depth at the expense of breadth." A learned per-task picker is what cuts the breadth back down. So library plus learned picker is the pair that works.
- **Humans:** the power law of practice looks like a steady fall. But for each single person on a single task, a fast-then-flat curve fits better, in every one of 40 data sets. The long fall comes from averaging many skills that flatten at different times.
- **Chunking theory:** the fall continues only because the world always holds a next, bigger, rarer pattern to learn.
- **Etzioni (STATIC):** a program that read the domain rules once, with no experience, matched or beat the rules PRODIGY had learned. Much of the "learning" was a one-time compile of the domain. That matches our "every fix helps from round 1".

**How the utility problem was solved**
1. Score each learned rule: time saved × how often it applies − cost of checking it. Delete rules below zero (Minton, PRODIGY).
2. Be picky at every stage: what to learn from, what to store, what to keep, what to use (Markovitch and Scott).
3. Keep each rule cheap to check by limiting what a rule may say (Tambe and Rosenbloom). Our case of offering the heavy sort part to "max" is exactly their "expensive chunk".
4. Use an index so rules that cannot fire cost nothing (Doorenbos). With it, 5 of 7 systems learned over 100,000 rules with no big slowdown.
5. Learn a per-task picker (DreamCoder).
6. Keep the base strategy as a fallback, either by blending (ENIGMA) or by picking among a few whole strategies (Bao, a learned database optimizer).

**Conditions that seem needed for compounding**
- C1. The world must hold layers of patterns, so something is left to learn.
- C2. The tasks must climb as the learner improves.
- C3. Solutions must train a guide that cuts search width.
- C4. The cost of using stored knowledge is measured and controlled.
- C5. The guide has room to grow.
- C6. It is measured right: on a log axis, with the task mix held fixed.

**What our experiments lacked**
- C1 was missing. The EXE world had only 5 hidden motifs, and by rounds 10-15 we had found 3-5 of them. Flat is the expected result there.
- C2 was missing. Each round drew from the same fixed mix of task depths.
- C5 was missing. Our rankers are small, with hand-made features.
- C3 and C4 were only partly there. LAD3 keeps base tasks from getting slower, but its filter is hand-made and there is no measured worth per part.

**Three small tests, all PROPOSALS, none run**
- **T1:** a world with motifs hidden in layers. We would expect effort to fall in steps, one per layer. Today's flat world runs alongside as a control.
- **T2:** tasks that climb. Each round, draw tasks at the depth where the last round solved 20-80%.
- **T3:** replace LAD3's hand filter with Minton's measured worth per part, and retire parts that score below zero.

**What to trust less:** the Minton formula, COMPOSER, Harlow's exact curve and the chunking-theory details come from memory or search summaries. The file marks them [MEMORY] or [SNIPPET]. The rlCoP, ENIGMA, Polu, Jones and DreamCoder numbers were read from the paper text.
