time: 2026-11-28T09:58:56.956Z
source: agent-ae0e49dc5cc2434d7.jsonl
(helper output, saved verbatim; not owner text)

I could not create research/rl_checker/REPORT.md: the tool refused it ("subagents return findings as text"). The empty folder C:\Users\ilver\Desktop\AI\research\rl_checker exists. The full report is below, ready to save as that file. No code was run. Numbers are the papers' own; where I read only summaries, I say so.

## SHORT REPORT (plain)

**1. Proven to work, and at what size**
- **The main finding:** training only on a checker's verdict (tests pass, Lean accepts) makes a model get the right answer in **far fewer tries**. This holds from 1.5B to 671B.
  - Tina (1.5B + LoRA) reached 43.3% on AIME24 for **$9** of GPU time.
  - Open-RS (1.5B, 24 h on 4 GPUs, about $42): AMC23 went from 63% to 80%.
  - 1-shot RLVR: **one** training example lifted a 1.5B model on MATH-500 from 36.0% to 73.6%.
- **Self-play with a checker and no teacher works:**
  - Absolute Zero: a model proposes code tasks, a Python executor checks them. Gains of +5.7 / +10.2 / +13.2 points at 3B / 7B / 14B, with zero outside data.
  - Dr. Zero (Meta): a proposer makes questions and a solver learns to answer them with search. At 3B it scores 0.326 against 0.327 for the fully supervised Search-R1 (a tie), and beats the data-free R-Zero (0.256). It stops gaining after 2-3 rounds, and the 7B stops after round 2.
  - STP self-play prover (7B, Lean): 65.0% on miniF2F. It proves 26.3% of LeanWorkbook, against 13.2% for plain expert iteration.
  - AlphaProof: IMO silver level, with test-time RL on variants of each problem; it needs days of compute per problem.
- **Search plus a checker, with no training at all,** found new results: AlphaEvolve's 48-multiplication 4x4 matrix method and 0.7% of Google's compute recovered.
- **LoRA is enough for RL,** even at rank 1 (Thinking Machines). Replications say full fine-tuning pulls ahead later, so rank 8-16 is the safe choice.

**2. Weak or disputed claims**
- **"RL teaches new skills" is disputed.** The careful papers find mostly **sharpening**:
  - Yue et al. (NeurIPS oral): after RL, the base model matches or beats it at 256 tries, and coverage drops.
  - The "Invisible Leash" paper says the same.
  - Plain smarter sampling from the base model, with no training, nearly matches GRPO (Karan & Du, ICLR oral).
- **The evidence for new skills is limited:** ProRL needed very long RL at 1.5B, and STP and AlphaProof needed self-made harder tasks.
- **Random rewards "worked" on Qwen math** (+21 vs +29 for true rewards), but not on other models. Likely cause: test contamination. **So we always need a shuffled-reward control.**
- **Small-model numbers are shaky:** Open-RS did not hold up on AIME25.
- **Some prover numbers lean on bigger models:** DeepSeek-Prover-V2's 88.9% is the 671B model, and its small 7B prover works on subgoals that a big model writes. Kimina's small models are distilled copies.
- **No paper does RL on CPU.** All of them generate long answers on GPUs.

**3. ONE experiment for us (proposal, untested): CR1, a checker-rewarded twin scorer on bm1 T4**
- **Idea:** keep the frozen Qwen2.5-Coder-0.5B and add a small LoRA. Train it only on checker outcomes, so it picks the right twin (fix) more often.
- **Why it fits a CPU:** the model only scores short candidates, with no long generation.
- **Data, from TRAIN repos only:**
  - Plant 1-edit bugs (about 600 items, plus the 100 T4 train items).
  - Make twins with gc2's `twins.mjs`.
  - Reward = 1 if a twin matches the original on the 3 examples plus 300 fresh inputs (node `ev.js`), else 0.
- **Update:** one-step GRPO over each item's twins (group up to 8), plus a small pull back toward the frozen model, with LoRA rank 16.
- **Arms:**
  - A: frozen (the gc2/gc3 numbers).
  - B: shuffled rewards.
  - C: tuned.
- **Test once** on gc3's ORIG (66), RENAMED (66) and FRESH (80) sets, at budgets 50 and 200.
- **Compute:** step 0 is a 10-minute timing run under cpu_guard. My estimate is 5-9 h of training, about 1 day in total.
- **Pass line:**
  - **P1:** C beats A by at least 2 paired SE on RENAMED + FRESH (n=146) at budget 50, and the right-fix top-1 rate also rises by at least 2 SE.
  - **P2:** B beats A by less than 1 SE. If it does more, the gain is not from the checker.
  - **P3:** wrong claims do not rise.
  - **P4:** ORIG at budget 200 stays at least 0.864 minus 2 SE.
  - **P5:** look at 10 cases by eye before trusting the numbers.
- **What a pass means:** the checker made the donor's sense sharper. It would not show a new skill. The next step after a pass is a self-made harder-bug curriculum (STP style), the only proven route from sharpening to new skill.

---

## FULL CONTENT for research/rl_checker/REPORT.md

# RL from a CHECKER for small models: what is known (research, 2026-11-28)

Research only. No code was run. Numbers are the papers' own reports.

## 0. Short answer
- **Proven:** checker reward (code runs right / Lean accepts) makes a model better at finding the right answer in fewer tries. This holds at every size from 0.5B to 671B, and small 1.5B models gain cheaply.
- **Disputed:** new skills vs only sharpening. The careful papers say mostly sharpening: RL wins at 1 try, while the base model matches or beats it at 256+ tries. Long RL (ProRL) and self-play with a growing curriculum (STP, AlphaProof) give the best evidence of new reach.
- **For us:** this fits MODEL.md section 30 (guess and check). A checker-rewarded LoRA can sharpen the donor's sense (gc2/gc3), which lowers the try budget. It will not create a skill the donor lacks.
- **CPU:** no paper does RL on CPU. A scoring-only setup (rank candidates, no long generation) is CPU-feasible.

## 1. GRPO / RLVR
- GRPO (DeepSeekMath, https://arxiv.org/abs/2402.03300): sample a group of answers, check each, push up the ones above the group mean; no value network. Already in that paper: RL raised Maj@K but not Pass@K.
- RLVR = RL with a checker reward (tests, exact answer, proof checker), not a learned judge.

## 2. Sharpening vs new ability
**Sharpening side**
- Yue et al. (https://arxiv.org/abs/2504.13837, NeurIPS 2025 oral): math, code and vision, several models and RL methods. RL wins at small k; the base model passes it at large k, and pass@256 coverage drops. Distillation does add new patterns, but that path is ruled out.
- Invisible Leash (https://arxiv.org/abs/2507.14843): RL cannot reach answers the base model gives zero chance to; lost correct solutions usually outweigh new ones. (Read from the abstract and summaries.)
- Reasoning with Sampling (https://arxiv.org/abs/2510.14901, ICLR 2026 oral): MCMC "power" sampling from the untouched base model nearly matches GRPO, with no training, and keeps pass@k diversity.
- Spurious rewards (https://arxiv.org/abs/2506.10947): random rewards gave +21.4 on Qwen2.5-Math-7B MATH-500, against +29.1 for true rewards; no effect on Llama3 or OLMo2. A follow-up (https://arxiv.org/abs/2507.10532) blames contamination: on clean data only true rewards help. Lesson: always run a shuffled-reward control.
- 1-shot RLVR (https://arxiv.org/abs/2504.20571): one example took Qwen2.5-Math-1.5B MATH-500 from 36.0% to 73.6%; an entropy loss alone gave +27.4. Mostly unlocking.

**New-ability side**
- ProRL (https://arxiv.org/abs/2505.24864, NeurIPS 2025): R1-Distill-1.5B, 2,000+ steps with KL and reference resets. Pass@1 +14.7% math, +13.9% code, +54.8% logic. The biggest gains, and pass@k gains, came where the base was weakest at pass@128. Needs large GPU runs.
- Self-play curricula (STP, AlphaProof): the problems get harder as the model improves. This is the most convincing route past the base model.

**Verdict:** sharpening is proven. New ability is shown only with long, stabilised RL or with a curriculum or self-play that creates harder tasks.

## 3. Self-improvement from a checker, no teacher
- **STaR** (https://arxiv.org/abs/2203.14465), GPT-J 6B: keep only rationales that check, retrain, repeat. CommonsenseQA 72.5%, about equal to a 30x larger fine-tuned GPT-3 (73.0%).
- **ReST-EM** (https://arxiv.org/abs/2312.06585), PaLM 2: generate, filter by a binary checker, fine-tune, repeat. Beats human-data fine-tuning on MATH and APPS. Several rounds beat one round with 3x the data. On APPS, round 1 gives most of the gain (from a summary).
- **Absolute Zero** (https://arxiv.org/abs/2505.03335), Qwen2.5-Coder 3B/7B/14B: proposer plus solver, with a Python executor checking both. +5.7/+10.2/+13.2 points, zero outside data.
- **Dr. Zero** (https://arxiv.org/abs/2601.07055), Qwen2.5 3B/7B Instruct: a proposer makes questions; a solver answers with a search engine; HRPO groups similar questions to save sampling.
  - Average exact match: 3B 0.326 vs supervised Search-R1 0.327 and R-Zero 0.256; 7B 0.372 vs 0.384.
  - Peaks after 2-3 rounds; 7B stalls after round 2.
  - Cost: one 8xH100 node, about 120 GPU-hours per proposer round.
  - Limits: only short QA; MuSiQue lags (0.104 vs 0.168).
- **STP** (https://arxiv.org/abs/2502.00212, ICML 2025), 7B: a conjecturer makes Lean statements just hard enough; the prover learns by expert iteration.
  - miniF2F-test 65.0% at pass@3200 (model card: 61.7% vs base 53.3%).
  - LeanWorkbook 26.3% vs 13.2% for plain expert iteration.
  - About 120M proofs generated.
- **DeepSeek-Prover-V2** (https://arxiv.org/abs/2504.21801): a big model writes subgoals, a 7B proves them, then RL on Lean's verdict.
  - 671B: 88.9% at pass@8192.
  - 7B: about 75.6% at pass@32 and 82.0% at pass@8192 (garbled table text; check the PDF).
- **Kimina-Prover** (https://arxiv.org/abs/2504.11354), 72B RL: 80.7% at pass@8192; a later version reports 92.2% with test-time RL. The 1.5B/7B copies are distilled.
- **AlphaProof** (Nature 2025, https://www.nature.com/articles/s41586-025-09833-y): RL in Lean on 80M auto-formalised statements, plus test-time RL on problem variants. Solved 3 of 5 non-geometry IMO 2024 problems, silver level with AlphaGeometry 2. Days of compute per problem.
- **AlphaEvolve** (https://arxiv.org/abs/2506.13131): no weight training. An LLM proposes code edits, an evaluator program scores them, evolution keeps the best.
  - 4x4 complex matrix multiply in 48 multiplications (complex numbers only; critique: https://cs.nyu.edu/~davise/papers/AlphaEvolveNotes.pdf).
  - 0.7% of Google's compute recovered; a 23% kernel speedup.
- **Common pattern:** the checker is the only judge, and new tasks keep the model at the edge of what it can do. AlphaEvolve is close to our gc2 "twins + run" loop.

## 4. Small models and cost
- **Tina** (https://arxiv.org/abs/2504.15777): LoRA GRPO on R1-Distill-1.5B, AIME24 43.3%, $9 for the best run.
- **Open-RS** (https://arxiv.org/abs/2503.16219): 1.5B, 4xA40 for 24 h, 7k samples, about $42. AMC23 63% to 80%, AIME24 46.7%. Unstable when trained longer; AIME25 did not hold up.
- **DeepSeek-R1 report:** for small models, distillation beat RL (ruled out by the owner).
- **CPU:** no work found. All of the above generate thousands of tokens per sample on GPUs. Scoring short candidates needs about 100-1000x less compute (our estimate).

## 5. LoRA vs full fine-tune for RL
- **Thinking Machines** (https://thinkingmachines.ai/blog/lora/): with outcome rewards, LoRA matches full fine-tuning even at rank 1 (math, models such as Qwen3-0.6B). Reason given: RL delivers about one bit per episode. Put LoRA on all layers, including the MLP ones, with about a 10x learning rate.
- **Replications** (https://huggingface.co/docs/trl/main/en/lora_without_regret, a SmolLM3 run): full fine-tuning pulls ahead later, and rank 64 beat rank 1 in one run. Successes so far are math only.
- **For us:** rank 8-16 on all linear layers. The base stays frozen and the adapter can be thrown away.

## 6. Experiment CR1 (proposal, untested)
**Question:** does a LoRA trained only on checker outcomes make the frozen Qwen2.5-Coder-0.5B "looks intended" sense better on bm1 T4 than the frozen model? No LLM teacher.

**Data, TRAIN repos only:**
- Plant 1-edit bugs: about 600 items, plus the 100 T4 train items.
- Twins via gc2 `twins.mjs`, kept only if they pass the 3 examples.
- Reward = 1 if a twin matches the original on the examples plus 300 fresh inputs (`ev.js`), else 0.

**Update:**
- One-step GRPO over each item's twins (group up to 8: the right twin plus the hardest wrong ones).
- Advantage = reward minus the group mean; loss = minus the sum of advantage x log-likelihood.
- A small KL term to the frozen model; LoRA rank 16 on all linear layers; 1-2 passes.

**Arms:**
- A: frozen (reproduce gc2/gc3 first).
- B: shuffled rewards.
- C: tuned.

**Test once:**
- Sets: gc3 ORIG (66), RENAMED (66), FRESH (80).
- Budgets 50 and 200, with tau refit on TRAIN only.
- Also report right-fix top-1.

**CPU:**
- Run under cpu_guard (Idle priority, under 90% CPU, at most 2 processes).
- Step 0: a 10-minute timing run.
- Estimate: 3-6 s per 400-token forward plus backward, so 5-9 h of training. If slower, cut to 300 items or 4 twins per item.
- About 1 day in total.

**Pass line (fixed before any number):**
- **P1:** C minus A, paired, on RENAMED + FRESH (n=146) at budget 50, is at least +2 SE, and right-fix top-1 rises by at least 2 SE.
- **P2:** B minus A is under 1 SE; otherwise P1 does not count.
- **P3:** wrong claims are no higher than A plus 1 SE.
- **P4:** ORIG at budget 200 is at least 0.864 minus 2 SE.
- **P5:** look at 5 wins and 5 losses by eye first.

**Meaning:**
- **FAIL:** say plainly "checker-RL did not sharpen the sense at this size".
- **PASS:** a sharper sense needing fewer tries, not a new skill.
- **Next step after a pass:** the proposer makes harder bugs (2 edits, bugs the current model misses), STP style.
