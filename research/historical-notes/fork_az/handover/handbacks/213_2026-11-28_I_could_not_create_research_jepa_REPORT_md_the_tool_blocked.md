time: 2026-11-28T10:00:59.466Z
source: agent-a8a21156139f9c261.jsonl
(helper output, saved verbatim; not owner text)

I could not create research/jepa/REPORT.md: the tool blocked the file write for me as a subagent. The full report text is at the bottom so you can save it there. I ran no code; all numbers come from the papers themselves.

PLAIN REPORT

1) What is proven
- JEPA is good at learning features from images and video.
  - LeJEPA reaches 79% on ImageNet (frozen features, linear probe) with one knob. https://arxiv.org/abs/2511.08544
- JEPA planning works for short robot steps with goal pictures.
  - V-JEPA 2-AC pick-and-place: 80% for a cup and 65% for a box, versus 15% and 10% for Octo. That is only 10 tries per task, 16 s per action. https://arxiv.org/abs/2506.09985
  - The same group's follow-up: from one goal picture, flat planning scores 0% and their 2-level planner 70%. So the 80% needed hand-given sub-goals. https://arxiv.org/abs/2604.03208
  - LeWorldModel (15M parameters) plans in under 1 s and wins on Push-T and Reacher. It loses on Two-Room and on the 3D Cube task. It handles short horizons only. https://arxiv.org/abs/2603.19312
- For text and code, a JEPA term added to normal next-word training helps a little (LLM-JEPA, 5 seeds). https://arxiv.org/abs/2509.14252
  - English to regex, Llama-1B: 57.3 to 71.5.
  - GSM8K: 32.4 to 36.4.
  - Spider: 47.5 to 50.6.
  - Qwen3-1.7B GSM8K: 44.3 to 45.0.
  - It doubles training compute.
  - Without the word loss the model outputs only empty strings. So meaning prediction is a helper, not a replacement.
- Meaning-space retrieval as a guess, then a check, works for Lean.
  - LeanDojo ReProver finds the right premise in its top 10 38.4% of the time, versus 17.2% for word overlap. Two other papers reproduced this. https://arxiv.org/abs/2306.15626
  - This is our "guess + check" rule.

2) What is hype
- "Thinking in latent space beats word reasoning" is not true on math.
  - Coconut gets 34.1 on GSM8K versus 42.9 for plain word reasoning (GPT-2). https://arxiv.org/abs/2412.06769
  - Its puzzle win (97.0) is matched by a method with no latent at all (98.2).
  - A critique paper finds its latent tokens follow dataset shortcuts. https://arxiv.org/abs/2512.21711
- JEPA-Reasoner claims 51.9 vs 20.8 on GSM8K. It is one run with no seeds, a weak baseline, and the paper's own percentages do not match its numbers. https://arxiv.org/abs/2512.19171
- Large Concept Model has the best overlap scores but the worst fluency (0.77 vs 0.97). Its own authors say code and math are fragile in concept space. https://arxiv.org/abs/2412.08821
- Diffusion code models are faster, not smarter: about equal quality.
- JEPA on code edits does not work yet.
  - CodeWM (1.1M parameters) collapses after about 700 steps and has no real test. https://eren23.github.io/codewm-paper-public/
  - CodeLeWM: the edit-aware model did not beat one that ignores the edit. https://github.com/AbdelStark/CodeLeWM
- The code world model that does work, Meta CWM (65.8% SWE-bench Verified), predicts execution states as tokens, not as embeddings. https://arxiv.org/abs/2510.02387
- Transfer to software changes: one-character bugs barely move an embedding, and errors grow with plan length. So JEPA fits only as a cheap guess ranker, with the checker deciding. That matches MODEL.md section 30 and our zoomview result.

3) One experiment (proposal, not tested): JEPA-1 on bm1 T5, the Lean lemma task
- Why T5: it is our weakest family (best 0.147, open mode 0). It is the one place where meaning-space guessing has a reproduced gain. Lean checks exactly.
- Training data: knowledge/mathlib/out/theorems.jsonl has 33,700 Mathlib theorems, each with its statement and the lemmas its proof used.
  - Take pairs only from modules not in T5 dev or test, about 8,000 pairs.
  - An earlier tiny test (k_premise_law.json, 26 pairs) learned nothing.
- Embeddings: frozen Qwen2.5-Coder-0.5B states, about 3-5 h on CPU at Idle priority, or the stripped tp1 encoder (4.8x faster).
- Arms, all on the same 129 test items:
  - A: name overlap (today 0.147).
  - B: raw cosine between goal and candidate, no training.
  - C, "words": Qwen's likelihood of the candidate given the goal.
  - D, "meaning" (JEPA): a small model predicts the lemma's embedding from the goal's embedding, with SIGReg. Candidates are ranked by distance.
  - D2: D trained on shuffled pairs (control).
  - E, guess + check: Lean checks the best arm's top 3.
  - Bonus: open mode, ranking all lemmas of the same field, Lean checks the top 10.
- Pass lines (write them before any number):
  - P1: D top-1 on test beats max(A, B, C) by more than 2 paired SE (about +0.08).
  - P2: D beats D2 by more than 2 SE.
  - P3: E check@3 is at least 0.35.
  - Settings are chosen on dev only. Test runs once. Look at 5 items by eye first.
- What the result means:
  - P1 and P2 pass: predicting meaning beat predicting words here.
  - C wins: words are the better guess on this task.
- Cost: about 1 day of CPU. No GPU, no money, no other machines.

===== FULL TEXT FOR research/jepa/REPORT.md =====
# JEPA research: does "predict the meaning, not the words" help reasoning and planning? (2026-11-28)
Research only (web + papers). No code run. Numbers are the papers' own. [MEASURED] = paper number; [WEAK] = small n / one run / own demo; [PROPOSAL] = ours, untested.

## Short answer
- JEPA works for LEARNING FEATURES (images, video): proven.
- PLANNING: works in small robot/toy worlds, short horizons, with goal pictures; small tests (10 tries per task).
- TEXT/CODE/MATH: a JEPA term ADDED to next-word training helps a bit (LLM-JEPA). Nobody has shown that meaning-only thinking beats word thinking on real reasoning. Coconut is worse than chain-of-thought on GSM8K; JEPA-Reasoner is one run with a weak baseline.
- CODE CHANGES: two tiny JEPA attempts, no gain (one collapses, one ignores the edit).
- Best measured meaning-space win near us: retrieval as a GUESS, then checked (LeanDojo ReProver R@10 38.4 vs BM25 17.2) = our guess + check (MODEL.md 30).

## 1. Proven [MEASURED]
1a LeJEPA (2511.08544): JEPA + SIGReg (push embeddings to a round Gaussian), one knob, ~50 lines; ImageNet-1k linear probe 79% ViT-H/14; 60+ architectures, 10+ datasets. Features, not reasoning.
1b V-JEPA 2-AC (2506.09985): <62 h unlabeled Droid robot video (~23k clips), no data from test labs. Plan = CEM (800 samples, 10 rounds) minimizing L1 between predicted embedding and GOAL PICTURE embedding; 1 step then replan; 16 s/action on RTX 4090 (Cosmos 4 min). Success, 10 trials per task per lab, avg 2 labs: reach 100, grasp cup 65, grasp box 25, reach-w-obj 75/75, pick-place cup 80, box 65. Octo: 15/0/15/70/15/10. Cosmos (lab 2) pick-place 0. Limits: needs goal pictures (no language), pick-place needs picture SUB-GOALS, camera tuned by hand, errors grow with horizon. Same group follow-up (2604.03208, incl. LeCun/Assran/Ballas): pick-place from ONE goal picture, flat planning 0%, 2-level planner 70%. [WEAK] n=10.
1c LeWorldModel (2603.19312, NeurIPS 2026): 15M parameters (5M ViT-Tiny + 10M predictor), 1 GPU, a few hours; next-embedding + SIGReg; plans <1 s, up to 48x faster than DINO-WM. Wins Push-T (+18 over PLDM, matches DINO-WM) and Reacher; loses Two-Room and OGBench-Cube. Short horizons only, needs action labels and varied data.
1d LLM-JEPA (2509.14252, ICLR 2026): next-word loss + predict embedding of view 2 (code) from view 1 (text); embedding = last-token last-layer state. 5 seeds, mean +- sd: Llama-3.2-1B NL-RX-SYNTH 57.29+-5.32 -> 71.46+-1.34; NL-RX-TURK 22.49 -> 30.94; GSM8K 32.36 -> 36.36; Spider 47.52 -> 50.55; OpenELM-1.1B NL-RX 12.07 -> 25.40; gemma-2-2b 33.65 -> 43.12; OLMo-2-1B 87.09 -> 87.52; Qwen3-1.7B GSM8K 44.32 -> 45.00; R1-Distill-1.5B GSM8K 13.87 -> 15.04; Llama-3.1-8B NL-RX 35.77+-6.60 -> 63.57+-16.81 (noisy). Pretraining NL-RX 54.38 -> 60.59. ~2x training compute; 2 extra grid-searched knobs. Without the word loss the model outputs only empty strings: helper, not replacement.
1e Latent reasoning. Coconut (2412.06769), GPT-2, GSM8K / ProntoQA / ProsQA: no-CoT 16.5/93.8/76.7; CoT 42.9/98.8/77.5; iCoT (no latent) 30.0/99.8/98.2; Coconut 34.1/99.8/97.0. Worse than CoT on math; puzzle win matched without latents. Critique 2512.21711: latent tokens barely react to steering, exploit shortcuts (MMLU, HotpotQA). 2510.12167: sample-and-rerank gains transfer only marginally. JEPA-Reasoner (2512.19171): 0.9B, GSM8K 8-shot 51.9 vs own baseline 20.8; [WEAK] one run, no seeds, its own percentages are inconsistent, baseline weak (Qwen3-0.6B 42.5 by the same authors).
1f Large Concept Model (2412.08821), 7B, next SONAR sentence embedding: ROUGE-L best (CNN-DM 36.47 vs Llama-3.1-8B 34.97; XSum 23.71 vs 20.35) but lowest fluency (CoLA 0.767 vs 0.973) and coverage (SH-5 0.459 vs 0.692); a small Llama beat it on stories. Authors: code, numbers and links are fragile in concept space; continuous prediction fits exact tasks (code, math) poorly.
1g Diffusion code models (2506.17298, 2509.11252, 2506.20639): about equal to same-size word-by-word models, much faster (Mercury 737-1109 tok/s; HumanEval 85.4 vs Qwen3-8B 85.1); The Batch: Mercury lost to DeepSeek-Coder-V2-Lite on all six benchmarks. Speed proven, better reasoning not.
1h Meta CWM 32B (2510.02387): trained on Python execution traces + Docker agent steps; SWE-bench Verified 53.9 (65.8 with test-time scaling), CruxEval-O 94.3. Predicts states AS TOKENS.
1i JEPA on code edits: CodeWM (eren23.github.io/codewm-paper-public, 1.1M parameters, AST state + edit action): encoder collapses after ~700 steps, no downstream test. CodeLeWM (github.com/AbdelStark/CodeLeWM): edit-aware variants did not beat the no-edit baseline; blocks coding-gain claims. No paper predicts code-change test outcomes in embedding space with a measured gain.
1j LeanDojo ReProver (2306.15626): premise retrieval R@10 38.4 vs BM25 17.2; R@1 13.5 vs 6.7; reproduced (39.6; ~38).

## 2. Hype
- "JEPA replaces next-word LLMs": no evidence for language, code or math; LLM-JEPA fails without the word loss.
- "Latent thinking beats CoT": not on math (34.1 vs 42.9); the puzzle win is matched without latents; shortcuts found.
- "V-JEPA 2 plans zero-shot": short steps, goal pictures, hand sub-goals, n=10; flat planning from one goal picture = 0%.
- "Latent code world models": two tiny attempts, no gain; the working one (CWM) predicts in tokens.
- "Diffusion makes LLMs smarter": faster, about equal quality.

## 3. Transfer to software changes
JEPA planning = try actions, predict the next embedding, keep the one closest to the goal embedding, repeat. For code: action = edit, goal = intent. Problems: (1) one-character bugs barely move embeddings (our zoomview; CodeLeWM ignores the edit), and goals must be exact; (2) errors grow with horizon. Fit: a cheap GUESS RANKER (which edit / lemma / input first); the checker decides (MODEL.md 30). VISION.md 2's "numbers hold intent" = a JEPA target: good for finding and ranking, not for the exact answer.

## 4. Experiment JEPA-1 [PROPOSAL]: meaning guess vs word guess on bm1 T5
Why: weakest family (closed 0.147, open 0); reproduced meaning-retrieval gain in the literature; exact checker (Lean); knowledge/mathlib/out/theorems.jsonl = 33,700 theorems with statement + proof lemmas. Earlier tiny test (k_premise_law.json, 26 pairs, 525 laws): hit@10 0%.
Data: (goal statement, statement of a lemma its proof used), only from modules not in T5 dev/test; about 8k pairs + all T5 candidate statements. Frozen Qwen2.5-Coder-0.5B: mean of last-layer token states, or the last-token state (choose on dev). 3-5 h CPU at Idle; the tp1 stripped encoder is 4.8x faster.
Arms (129 test items): A name overlap (0.147); B raw cosine, no training; C WORDS = frozen Qwen log-likelihood of the candidate given the goal; D MEANING = 2-layer MLP (~2M weights) predicts the lemma embedding from the goal embedding, distance loss + SIGReg, rank by distance; D2 = D on shuffled pairs; E = top-3 of the best arm checked by Lean in one batch (check@3). Bonus open mode: rank all lemmas of the field, Lean-check the top 10.
Pass lines (research/jepa/PASS_LINES.md, written before any dev/test number): P1 D top-1 test > max(A,B,C) + 2 paired SE (~+0.08). P2 D > D2 by 2 SE. P3 E check@3 >= 0.35. Knobs on dev only; test once; inspect 5 items by eye.
Reading: P1+P2 = meaning beats words here; C wins = words are the better guess; P3 alone = guess + check helps regardless.
Cost: ~1 day CPU (embedding 3-5 h, training minutes, ~1,700 word-likelihood forwards <1 h, one Lean batch each for dev and test). No GPU, money or other machines.

## Sources
LeJEPA arxiv.org/abs/2511.08544 · V-JEPA 2 arxiv.org/abs/2506.09985 · HWM arxiv.org/abs/2604.03208 · LeWM arxiv.org/abs/2603.19312 · LLM-JEPA arxiv.org/abs/2509.14252 · Coconut arxiv.org/abs/2412.06769 · critique arxiv.org/abs/2512.21711 · arxiv.org/abs/2510.12167 · JEPA-Reasoner arxiv.org/abs/2512.19171 · LCM arxiv.org/abs/2412.08821 · Mercury arxiv.org/abs/2506.17298 · dLLM code study arxiv.org/abs/2509.11252 · DiffuCoder arxiv.org/abs/2506.20639 · CWM arxiv.org/abs/2510.02387 · CodeWM eren23.github.io/codewm-paper-public · CodeLeWM github.com/AbdelStark/CodeLeWM · LeanDojo arxiv.org/abs/2306.15626 · surveys arxiv.org/abs/2604.02029, arxiv.org/abs/2507.06203
