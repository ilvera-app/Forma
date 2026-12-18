# RL from a CHECKER for small models (research, 2026-11-28; saved by main from the helper's text)
Research only, no code run. Numbers are the papers' own.

## Short answer
- PROVEN: checker reward (tests pass / Lean accepts) makes a model find the right answer in fewer tries, 1.5B to 671B. Cheap at 1.5B: Tina (LoRA, $9) AIME24 43.3%; Open-RS AMC23 63->80% (~$42); 1-shot RLVR MATH-500 36.0->73.6%.
- Self-play with checker, no teacher: Absolute Zero (Python executor) +5.7/+10.2/+13.2 at 3B/7B/14B; Dr. Zero 3B 0.326 vs supervised Search-R1 0.327 (stalls after 2-3 rounds); STP Lean prover 7B miniF2F 65.0%, LeanWorkbook 26.3% vs 13.2% expert iteration; AlphaProof IMO silver (days of compute per problem).
- Search + checker without training: AlphaEvolve (close to our gc2 twin loop).
- LoRA is enough for RL (Thinking Machines; rank 8-16 safe).
- DISPUTED: "RL teaches new skills". Yue et al. (2504.13837), Invisible Leash (2507.14843), Reasoning with Sampling (2510.14901): mostly SHARPENING; base model matches at 256 tries. New reach only with long RL (ProRL 2505.24864) or self-made harder tasks (STP, AlphaProof).
- Random rewards "worked" on Qwen math (+21 vs +29), likely contamination (2506.10947, 2507.10532): ALWAYS run a shuffled-reward control.
- No paper does RL on CPU; scoring short candidates (no long generation) is CPU-feasible.

## Proposed experiment CR1 (untested)
LoRA (rank 16) on frozen Qwen2.5-Coder-0.5B, trained only on checker outcomes to rank twins (gc2) better. Data: TRAIN repos only, ~600 planted 1-edit bugs + 100 T4 train; reward = twin matches original on examples + 300 fresh inputs. One-step GRPO over each item's twins, small KL to frozen. Arms: A frozen, B shuffled rewards, C tuned. Test once on gc3 ORIG/RENAMED/FRESH at budgets 50/200.
Pass: P1 C-A >= +2 paired SE on RENAMED+FRESH @50 and top-1 right fix up >= 2 SE; P2 B-A < 1 SE; P3 wrong claims not up; P4 ORIG @200 >= 0.864-2SE; P5 look at 10 cases.
A pass = sharper sense, fewer tries; not a new skill. Next after a pass: self-made harder bugs (STP style).
Links: 2402.03300 (GRPO), 2203.14465 (STaR), 2312.06585 (ReST-EM), 2505.03335 (Absolute Zero), 2601.07055 (Dr. Zero), 2502.00212 (STP), 2504.21801 (DeepSeek-Prover-V2), 2504.11354 (Kimina), nature s41586-025-09833-y (AlphaProof), 2506.13131 (AlphaEvolve), 2504.15777 (Tina), 2503.16219 (Open-RS), 2504.20571 (1-shot RLVR), thinkingmachines.ai/blog/lora.
