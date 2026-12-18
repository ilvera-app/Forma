time: 2026-11-23T17:05:47.219Z
source: agent-a80f69fab11ce7f32.jsonl
(helper output, saved verbatim; not owner text)

Notes saved to C:\Users\ilver\Desktop\AI\toyworld\research4\NOTES.md. Short version below. I read the abstract or page for the arXiv IDs listed, but I did not find size-by-size numbers for most of them. Those are marked UNVERIFIED.

**1. Tree and syntax diffusion**
- **Tree Diffusion** (Kapur, Jenner, Russell; arXiv 2405.20519; ICLR 2025). I read the paper.
  - It adds noise as small random subtree swaps. A model learns to undo them by picking a place and a new piece. Every edit stays legal in the grammar.
  - A value net guesses the edit distance to the goal. Beam search (beam 64, 5000 expansions) uses it. The program is run after each edit, so it can debug itself.
  - It was trained on programs of at most 8 primitives, with a 512-token limit. It only covers 2D shapes and TinySVG. There are no variables, loops or strings.
  - It beats the older approaches on the number of expansions needed. The exact percentages are only in a figure I could not read.
  - It fits our no-text rule, but it is tiny. I found no paper that shows tree diffusion working on programs near 26-40 nodes.
- **DiffuCoder** (arXiv 2506.20639) is masked diffusion over text. It breaks the no-text rule. The only useful idea is that fill order is free, not left to right.
- **arXiv 2508.01473** (diffusion code LM with syntax structure): I only saw the abstract. It is text, so it does not fit.

**2. Beating top-down commitment**
- **CrossBeam** (arXiv 2203.10452): bottom-up search where a net picks which built pieces to join. It explores much less space than older search. It fits our rules. I have no size numbers.
- **LambdaBeam** (arXiv 2306.02049): CrossBeam plus lambdas. It beats neural, symbolic and LLM baselines on list programs, per the abstract. It fits.
- **ExeDec** (arXiv 2307.13883): predicts the next sub-goal as an output value, step by step. It reports 2x to 4x better compositional generalization. It is the closest thing to our witness idea. The difference is that its sub-goal is a learned guess, not a derived rule.
- **AbstractBeam** (arXiv 2405.17514): library learning plus bottom-up beam search. Shorter programs mean shallower search. It says search growth with length is the core limit.
- **DreamCoder / Stitch / LILO** (LILO is arXiv 2310.19791): learn reusable pieces from solved programs. LILO beats DreamCoder on 3 domains. The exact gain is UNVERIFIED; one third-party site says +33 points on REGEX. Skip the LLM naming part. It fits.
- **Write-Execute-Assess** (arXiv 1906.04604): policy plus value net plus SMC search, run on partial programs. The value net helped there.
- **Improved Tree Search / MCTS** (arXiv 2303.07166): its learned value gave no gain. So value nets are not a sure win.
- **Execution-guided ARC synthesis** (arXiv 2507.15877): tree search over instruction steps. I only read the title and snippet.
- **Draft-then-repair**: I found little solid work beyond the Differentiable Fixer (arXiv 2006.10924). Tree Diffusion is the modern form of it.
- **Li and Ellis** (arXiv 2406.08316): fine-tuned LLMs are strong in-distribution and weak out of distribution. This matches our finding that more data and a bigger model did not help.

**3. Accuracy that does not fall with size**
- I found no paper that claims this. They say the opposite:
  - arXiv 2303.06018: token-by-token accuracy falls fast with length, and BUSTLE solves none over 40 tokens.
  - arXiv 1809.04682: candidates grow exponentially with length.
- The nearest answers shrink the problem instead of improving the picker. They either make the program short with a library, or split it by sub-goal (ExeDec, 2303.06018).

**Ranked ideas for a small CPU test** (all proposals, untested)
1. **Library of big pieces (Stitch-style).**
   - Build: find repeated subtrees in our solved small programs. Add the top ~30 as single kernel-checked moves. Re-run the big wishes with the same time budget.
   - Measure: percent of size 26-40 wishes built, number wrong, time, and node count in the new vocabulary.
   - Pass line: built rises from 12-18% to at least 30%, with 0 wrong. If it stays under 20%, drop it.
2. **Bottom-up fallback (CrossBeam-lite).**
   - Build: on wishes where top-down fails, enumerate values from the leaves, drop duplicates by their outputs on the examples, and score pieces by how many example rows or fields match. No net at first.
   - Measure: how many of the failed big wishes it solves in the same CPU budget, and the overlap with top-down successes.
   - Pass line: it solves at least 15% of the top-down failures, so the union is above 30%, with 0 wrong.
3. **Sub-goal as a value (ExeDec) plus repair.**
   - Part A: a tiny model predicts the next step's output table. The join is kernel-checked.
   - Part B: when stuck, keep the partial tree, delete only the hardest hole, and re-propose just that subtree. Each edit is a legal move.
   - Measure: percent built and steps used, against restarting from scratch with equal budget.
   - Pass line: repair beats restart by at least 10 points, with 0 wrong.

Idea 1 is cheapest (no training), idea 2 is next, and idea 3 needs a small training run. Test with and without any learned value score, because arXiv 2303.07166 found it gave no gain.
