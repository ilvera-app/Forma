# COMPOUNDING.md: who has measured "effort keeps falling", and why (2026-12-11)

Research only. No runs, no downloads.
Labels: [CHECKED] = numbers read from the paper text today. [SNIPPET] = from abstracts or search summaries only. [MEMORY] = known from the literature, not re-checked today.
This does not repeat research2/PAPERS.md or FORUMS.md (DreamCoder, Stitch, Go-Explore, POET, AbstractBeam and "Library Learning Doesn't" are there).

## 0. Short answer
- Almost every learning loop that reports per-round numbers shows our shape: **one big jump, then smaller and smaller steps, then flat.**
- The loops that keep falling for a long time all have one of two things:
  1. **The tasks get harder by themselves** as the system gets better (self-play opponent, a dense ladder of slightly harder statements).
  2. **The world has a deep pile of patterns**: many small common patterns, then bigger, rarer ones, and so on. Learning keeps finding the next layer.
- The utility problem (learned rules slow the system) was solved in 4 ways. **Count the cost of every rule and drop the bad ones; make each rule cheap to check; make unused rules cost nothing; and pick per task which rules to offer.** The last way is the one closest to our LAD3 fix.

## 1. Per-round curves that were measured

### 1a. rlCoP, a theorem prover that learns from its own proofs [CHECKED]
Kaliszyk, Urban, Michalewski, Olšák, NeurIPS 2018 (arXiv 1805.07563). Mizar tasks: 29,272 training and 3,252 test. Same budget each round: 200,000 steps.

| round | test proved |
|---|---|
| 0 (no learning) | 804 |
| 1 | 1,354 (+550) |
| 2 | 1,519 (+165) |
| 3 | 1,566 (+47) |
| 4 | 1,595 (+29) |
| 5 | 1,624 (+29) |
| 6-10 | 1,577 to 1,621 (flat) |

- **This is exactly our shape.** Round 1 gives most of the gain, and it is flat after round 5.
- The guided prover also runs 4x slower per step (16,200 against 64,300 steps per second). That is a small utility problem.
- The authors do not say why it stopped. Their guess is the hand-made features.

### 1b. ENIGMA loop in the E prover [CHECKED]
Jakubův and Urban, arXiv 1904.01677. Mizar, 10 s per problem. The base strategy solves 14,933.
- Solved by the learned strategy blended with the base strategy, rounds 0 to 3: 20,366, 22,839, 23,467, 23,753.
- The gains are +35.8%, then +16.5, +4.2 and +1.9 points. In the authors' words, the "highest improvement is achieved after the first learning".
- On a 10k subset, 6 rounds: +28.8%, 45.7, 50.9, 54.3, 54.9, 56.4, 58.5%. Still rising, but by tiny steps.
- **A bigger model at the end bought more than more rounds did**: depth 9 → 16 went from +58% to +70%.
- **Their utility fix was a blend**: about half the choices come from the old strategy. The blend "loses less solutions" than the learned guide alone. This is the same idea as our "base tasks must never be slower".

### 1c. Expert iteration on Lean, OpenAI [CHECKED]
Polu et al. 2022, arXiv 2202.01344.
- mathlib-valid pass@1 rose over 9 rounds from 56.3% to 62.6%. Training statements proved rose from 67.8% to 76.0%.
- **The average proof got shorter, from 4.8 to 4.0 steps.** So effort per solved problem did fall.
- The curve is **a straight line against log compute**. Every new gain costs much more compute than the last.
- **At the same compute, expert iteration "dramatically outperforms proof search only".** On made-up inequality tasks, search alone stays at 0 at the hardest level, and expert iteration solves 6.
- Why it kept going, in the authors' view:
  1. it finds new, shorter proofs for things it already solved;
  2. each round it closes **slightly harder** statements, and those become next round's training data.
- Where it stalled: only 100 of 327 curriculum statements were closed. The authors blame "a lack of density": the ladder had gaps.
- Removing duplicates across rounds was needed to keep it stable.

### 1d. AlphaZero-style self-play: the clearest steady fall [CHECKED]
Jones 2021, "Scaling Scaling Laws with Board Games" (arXiv 2104.03113). Hex.
- **"For each additional 10x of train-time compute, about 15x of test-time compute can be eliminated."** That is a straight line on log-log axes, down to a floor of 1 search node.
- This is real compounding: more experience means less search per move, at the same strength, over the whole range tested.
- Expert iteration (Anthony et al. 2017, arXiv 1705.08439): the fast learner trains on the search's choices, then guides the next search. It beat REINFORCE and the old Hex champion MoHex [SNIPPET].
- **Why it keeps going:** the opponent is itself, so the task always gets harder at the same speed as the player. There is never a round where "everything learnable is learned".

### 1e. DreamCoder wake-sleep [CHECKED for numbers in the text]
Ellis et al., arXiv 2006.08381. The full curves are only in figures, so no per-round table.
- Text editing: before learning, 3.7% solved in about 235 s each. After learning, 79.6% solved in about 40 s each. **Both reach and effort improved.**
- Physics laws: 93% after 8 cycles. LOGO and towers: close to 100% after 20 cycles; no other method passed 60%.
- **Key sentence for us:** "Library learning decreases depth at the expense of breadth." The recognition model (a learned guide that looks at each task) cuts the breadth back down.
- So the library alone makes search wider (our bloat). **Library + a per-task learned picker** is the pair that works.
- The library is grown only when it shrinks the total description length (MDL). A new part must pay for itself across the whole set of solved tasks.
- Deeper libraries go with more tasks solved (r = 0.79).

### 1f. Learned query optimizers (databases) [SNIPPET]
- **Balsa** (arXiv 2201.01441) learns from scratch. It matched expert optimizers after about 2 hours of learning and was up to 2.8x faster after a few more hours.
  - It first trains in a cheap simulator to avoid disastrous plans, then in real runs.
  - It uses safe execution: slow plans are cut off by a timeout.
- **Bao** (arXiv 2004.03814) does not replace the old optimizer. It picks one of a few whole "hint sets" per query, using a bandit (Thompson sampling).
  - So the worst case is close to the old optimizer, and a bad choice can be undone per query.
  - Same idea as ENIGMA's blend: **choose among a few whole strategies, keep the base one**.
- **TenSet** (tensor compiler): a cost model pre-trained on 52M records cut search time by "up to 10x". This is a one-time jump from data, not a per-round curve.

### 1g. Humans: the power law of practice [CHECKED abstracts + MEMORY]
- Newell and Rosenbloom (1981): time per trial falls as a power of the number of trials, over very long practice (cigar rolling over years, for example).
- **Their chunking theory of why** [MEMORY]: the world has many small patterns that come up often, and fewer big patterns that come up rarely.
  - Small chunks are learned first and help a lot.
  - Each later chunk is bigger and is used less often.
  - So each new chunk helps a bit less, and the curve keeps falling slowly instead of stopping.
  - **The fall continues only because there is always a next, bigger pattern to learn.**
- **Warning** (Heathcote, Brown and Mewhort 2000, 40 data sets, 475 people): for each single person on a single task, an **exponential** fits better in every data set. Exponential means fast at first, then flat, like ours. The power law shows up when you **average many learners or many sub-skills** that each flatten at a different time.
  - So a "steady fall" can be many small jumps stacked at different times.
- **Learning to learn on NEW problems** (Harlow 1949, monkeys) [MEMORY + SNIPPET]: over hundreds of new two-choice problems, accuracy on the 2nd trial of a new problem rose slowly to about 90% or more.
  - What was learned was one general strategy ("win-stay, lose-shift").
  - So it rose slowly, then hit a ceiling.

### 1h. Soar chunking at scale [SNIPPET]
- Dispatcher-Soar learned 113,938 rules over 6,550 problems (Doorenbos 1993).
- With the standard matcher, match cost grew in line with the number of rules. That is the utility problem.
- With a better matcher (Rete/UL, "unlinking"), 5 of 7 systems learned over 100,000 rules with no big rise in match cost.

## 2. The utility problem and how it was solved

**The problem.** Minton, PRODIGY, around 1988: learned control rules made the planner slower, because checking every rule at every step costs more than the rules save. Soar had the same problem twice:
- "expensive chunks" (Tambe, Newell and Rosenbloom 1990): one rule can be very costly to match (NP-hard in the worst case);
- the "average growth effect" (Kim and Rosenbloom): many cheap rules together slow every step.

**The fixes:**

| # | fix | who | what it means for us |
|---|---|---|---|
| 1 | **Measure each rule's worth and delete the losers.** Worth = (time saved when used) × (how often it applies) − (cost of checking it). Measured during real use. Rules are also rewritten to be cheaper to check. | Minton, PRODIGY [MEMORY + SNIPPET] | Keep a running score per library part: tries saved minus tries added. Retire parts below 0. |
| 2 | **Be picky at every stage**: what experience to learn from, what to store, what to keep, what to use. | Markovitch and Scott 1993, "information filtering" [SNIPPET] | Our LAD3 relevance filter covers only "what to use". |
| 3 | **Make each rule cheap to check** by limiting what a rule may say (unique attributes). | Tambe and Rosenbloom 1989-90 [SNIPPET] | A part's cost must be bounded. L_sort offered to max broke this. |
| 4 | **Make unused rules cost nothing** with an index that never looks at rules that cannot fire. | Doorenbos, Rete/UL [SNIPPET] | Index parts by fingerprint, so an irrelevant part is never tried. |
| 5 | **Learn a per-task picker** that gives library parts weight only where they fit. | DreamCoder's recognition model [CHECKED] | This is what our hand filter does. It must be learned to compound. |
| 6 | **Blend with the base or pick a whole strategy**, so the worst case is the old system. | ENIGMA blend [CHECKED], Bao [SNIPPET] | Same as our LAD3 "base never slower". |
| 7 | **Add a statistical test before adding a rule**: add it only when confident that it helps on average. | Gratch and DeJong, COMPOSER 1992 [MEMORY, not re-checked] | Accept a new part only after it helps on held-out tasks. |
| 8 | **Keep few macros, ranked by how often they appear** in solutions. | Macro-FF, Botea et al. [SNIPPET] | Same as our "grow the most-reused fragment". |

**A sobering result (Etzioni 1990-91, [SNIPPET]).**
- PRODIGY's learning worked only because it found explanations that do not repeat (non-recursive).
- A program called STATIC found the same knowledge by reading the domain rules once, with **no experience at all**.
- It learned 26-77x faster and sped PRODIGY up as much as or more than the learned rules did.
- **Meaning:** much of what "learning" bought was a one-time compile of the domain. That is exactly a "one jump". **Our "every fix helps from round 1" is the same sign**: the gain is in the structure, not in the experience.

## 3. Conditions that seem necessary for compounding
From the cases above, effort keeps falling only when all of these hold:

1. **C1. Something is left to learn.** The world must hold many layers of patterns: small common ones, then bigger rare ones (the chunking theory). If the world has 5 hidden motifs, learning stops after the 5 are found.
2. **C2. The tasks move up with the learner.** Self-play, or a dense ladder where each round has tasks just past the edge (Polu: "slightly harder" statements; stalls from "lack of density").
3. **C3. Solutions become training data that change how the search runs**, not only what it can reach. The learned guide must cut breadth (AlphaZero value net, DreamCoder recognition model, Jones's 15x less search per 10x training).
4. **C4. The cost of using knowledge is controlled.** Per-part worth is measured, losers are retired, irrelevant parts cost zero, and the base stays as a fallback (fixes 1-6).
5. **C5. The guide has room to grow.** ENIGMA got more from a bigger model than from more rounds. rlCoP stalled with hand-made features.
6. **C6. It is measured right.** Each single skill flattens (exponential). A long fall shows up on a log axis, over many skills, with the task mix held fixed.

## 4. Which ones our experiments lacked
- **C1: lacking.** EXE2-EXE4 had a world with 5 hidden 2-step motifs. The grown moves found 3-5 of 5 by round 10-15. After that there was nothing new to learn. **Flat is the expected result in such a world, not a bug.** The LAD ladder has 18 tasks; LAD3 solved 13-14, and the rest need parts the ladder does not lead to.
- **C2: lacking.** Each round drew from the same fixed mix (8 depth-3 + 8 depth-4). Nothing got harder as the system got better. The hard tail (number tasks) had no stepping stones that led to it.
- **C3: partly there.** EXE3's learned step order cut tries 2-3x on solved tasks, but it was trained only on our own tiny solved set. No value-style guide cuts breadth on the hard tail.
- **C4: partly there.** LAD3 has fix 6 (base never slower) and a hand version of fix 5. It lacks fix 1 (a measured worth per part, with retirement) and fix 4 (zero cost for irrelevant parts). LAD2's "L_sort offered to max" is exactly Tambe's "expensive chunk".
- **C5: lacking.** The rankers are small, with hand-made features (like rlCoP).
- **C6: mixed.** EXE4 saw that the task mix shifted between windows. Means were driven by unsolved tasks counted at the cap.

**Plain conclusion.** Our "one jump, then flat" is the normal result for a fixed world with few patterns and fixed difficulty. rlCoP and ENIGMA show the same shape. Before we judge our learning, the world must have more to learn, and the tasks must climb.

## 5. Three small tests [PROPOSAL, none run]

**PROPOSAL T1: deep world, so C1 holds (about 30 min).**
- Change the EXE world generator to hide motifs in layers: 5 two-step motifs, then 5 motifs built from those, then 5 built from the layer-2 motifs.
- Use the same EXE3 learner, the same budget and 15 rounds.
- Pass line: median tries on held-out tasks fall in at least 3 separate steps (one per layer) in 2 of 3 seeds.
- A flat world (today's) runs alongside as a control.
- What it tells us: whether "flat" is the world's fault or the learner's fault.

**PROPOSAL T2: tasks that climb, so C2 holds (about 30 min).**
- Same world. Each round, draw tasks at the depth where the last round's solve rate was 20-80% (start at depth 3, go up to 6).
- Compare with the fixed mix.
- Pass line: tasks solved per round at the current edge stay at or above 50% while depth rises at least twice. Held-out tries at a fixed depth fall at least 25% from rounds 2-4 to 11-15.
- Hold the task mix fixed when measuring (C6).

**PROPOSAL T3: measured worth per library part, so C4 holds (about 30 min).**
- On LAD3, replace the hand relevance filter with Minton's score. Each part keeps a running "tries saved minus tries added" over the tasks where it was offered.
- Offer a part to a new task in order of score. Retire parts with a score below 0.
- Pass line: at least 12 of 18 tasks in 4 of 5 orders, no base task slower, 0 wrong in C. **And no hand filter.**
- What it tells us: whether a learned worth can replace the hand-made filter (LAD3's main weak spot).

## Sources
- rlCoP: https://arxiv.org/abs/1805.07563
- ENIGMA loop: https://arxiv.org/abs/1904.01677
- Polu et al., expert iteration in Lean: https://arxiv.org/abs/2202.01344
- Jones, Scaling Scaling Laws: https://arxiv.org/abs/2104.03113
- Anthony et al., ExIt: https://arxiv.org/abs/1705.08439
- DreamCoder: https://arxiv.org/abs/2006.08381
- Balsa: https://arxiv.org/abs/2201.01441
- Bao: https://arxiv.org/abs/2004.03814
- TenSet: https://github.com/tlc-pack/tenset
- Heathcote, Brown and Mewhort 2000, "The power law repealed": https://link.springer.com/article/10.3758/BF03196105
- Rosenbloom and Newell 1982, chunking and practice: https://cdn.aaai.org/AAAI/1982/AAAI82-061.pdf
- Tambe, Newell and Rosenbloom 1990, expensive chunks: https://link.springer.com/article/10.1007/BF00117107
- Kim and Rosenbloom 1996, average growth effect: https://cdn.aaai.org/AAAI/1996/AAAI96-114.pdf
- Doorenbos, matching 100,000 rules: https://mlanthology.org/aaai/1993/doorenbos1993aaai-matching ; thesis: https://www.csd.cs.cmu.edu/sites/default/files/phd-thesis/CMU-CS-95-113.pdf
- Minton et al., PRODIGY EBL: https://ijcai.org/proceedings/1987/46 ; Holder 1990: https://eecs.wsu.edu/~holder/pubs/p24-Holder-ICML-1990.pdf
- Markovitch and Scott 1993, information filtering: https://mlanthology.org/mlj/1993/markovitch1993mlj-information
- Etzioni, Why PRODIGY/EBL works: https://mlanthology.org/aaai/1990/etzioni1990aaai-prodigy ; STATIC: https://mlanthology.org/aaai/1991/etzioni1991aaai-static
- Macro-FF: https://arxiv.org/abs/1109.2154
- Harlow learning sets (via the Medin 1972 review): https://groups.psych.northwestern.edu/medin/documents/Medin1972PsychBull.pdf
