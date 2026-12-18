time: 2026-12-11T15:12:39.009Z
source: agent-a71cc307b8d73885a.jsonl
(helper output, saved verbatim; not owner text)

I wrote C:\Users\ilver\Desktop\AI\fork_az\guided\research3\RELEVANCE.md. It is web research only: no code was run and nothing was downloaded. I could not open the PDFs, so some numbers come from abstracts, reviews or summaries. Those are marked [not checked] in the file, as are the exact MaSh percentages and the detail of DreamCoder's model output (that one is from memory).

**Main findings**
- **Simple online k-NN and naive Bayes, with no LLM, are strong when only a few parts are offered.**
  - MaSh: naive Bayes and k-NN on symbol features. It learns from every proof the user finishes and has been the default in Isabelle for years. It works best combined with the hand rule MePo; that combination is called MeSh.
  - Tactician (Coq): online k-NN proves 25.8%, offline 15.0%. Graph2Tac, a neural model trained for 20 days, gets 26.1%. Both together get 33.2%. k-NN leads at short time limits.
  - DeepMath: k-NN beat the neural nets when fewer than 128 facts were offered.
- **Hand rules are hard to beat.** In Lean in 2025, the symbol rule MePo got recall@32 of 42.1%. The learned random forest got 22.3%.
- **Small features beat big ones.** In Lean, names plus pairs of symbols worked best; patterns of 3 overfit. This may fit our size-3 grammar filter's 7/18.
- **Too few tasks to train on is solved with made-up tasks.** DeepCoder and DreamCoder build fake tasks from the library itself. DeepCoder adds parts only when search fails ("sort and add") and was about 10 to 15 times faster. DreamCoder uses only 100 to 200 real tasks per domain. Without its relevance model, some domains stayed at 60% or less; with it they reached nearly 100%.
- **Features should describe behaviour, not names**, because new parts have new names. Property signatures are yes/no tests on input and output, such as "output is sorted". ENIGMA strips symbol names for the same reason.
- **Library size and speed:**
  - Offering more facts lowers proof rates after a short list. HOL(y)Hammer was best at 128 facts. LeanHammer passes only 16 to 32.
  - Provers solve far more problems when given only the facts the proof needs. Perfect selection would raise the ceiling from about 40% to about 56%.
  - A big library is fine if the selector is good: Kaliszyk and Urban added millions of mined lemmas and still gained.
  - The same slowdown is known as the utility problem (Minton's saved rules) and as "swamping" in case-based reasoning. The fix is to score each part as usefulness minus cost.
- **A warning about LLM library learning:** in LEGO-Prover and TroVE, saved lemmas were almost never reused. Our reuse is real (L_sort appears in 4 laws in lad2), but we should keep measuring it.

**Principles in the file**
1. "Similar task, same parts", using k-NN or naive Bayes updated after every solve.
2. Features describe behaviour, not names.
3. Rank the parts and grow the offered list only when search fails; no hard yes/no cut.
4. Rank by usefulness minus cost. This is our L_sort-for-max problem.
5. Train on made-up tasks, use "offered but not used" as free negative examples, and combine the hand filter with the learned one.

**Three tests, all PROPOSAL and untested**
- **T1:** Train naive Bayes and k-NN on about 2,000 made-up tasks built from library parts, using about 30 behaviour tests as features. Check how often the needed parts are in the top 3, against the hand filter (14/18) and the grammar filter (7/18).
- **T2:** Offer parts in rounds of 0, 1, 2 and 4, cheap parts first, with time slices. Run it on all 5 lad3 orders. The key check is max solved after sort.
- **T3:** Add 20, 100 and 400 correct but unneeded parts. See whether each selector's solved count and CPU time stay flat as the library grows.
