time: 2026-11-24T17:34:17.013Z
source: agent-a54d0e9748b8c3d5d.jsonl
(helper output, saved verbatim; not owner text)

Dr. Zero follow-up (arXiv:2601.07055). Read: https://arxiv.org/abs/2601.07055 (v2, revised 21 Jul 2026, COLM 2026) and https://arxiv.org/html/2601.07055 (HTML v2). The HTML text was cut at about 40% of the page. The rest is a model-extracted summary and is less reliable, so I mark those points [S]. Points from the verbatim text are [V]. Authors list Meta Superintelligence Labs affiliations for several authors, including Zhenrui Yue, who is also first author of the 2505.18454 HRPO paper from my earlier report. Those are two different papers.

(1) Self-evolution without data
- One base LLM (Qwen2.5 3B or 7B Instruct) is copied into two roles: a proposer and a solver. Both are search agents using only an external search engine (E5 over English Wikipedia). No human QA data is used.
- The proposer writes a question and answer from seed documents. The solver then answers it several times. The proposer's reward depends on the solver's pass rate. [V]
- Difficulty adapts through that reward. Per the paper's reward (Eq. 4, [V] in form), the reward is highest when exactly one of the n solver attempts is correct and falls linearly as more are correct. Questions the solver always gets right or always gets wrong earn no difficulty reward. A format reward is added. [V for the rule, S for details]
- The loop alternates: the proposer trains, then the solver trains on the generated data with GRPO. The paper reports 3 iterations. [S]

(2) HRPO vs GRPO
- GRPO (DeepSeekMath) baselines each sample against the other responses to the same prompt, with no critic. The paper uses GRPO for the solver. [V]
- The problem with GRPO for the proposer: each seed prompt needs several candidate questions, and each question needs several solver answers. The paper counts 4 proposer and 16 solver rollouts (20 total) for GRPO. [V]
- HRPO drops that nesting. Each seed prompt yields one question and 5 solver answers, so 6 rollouts in total. [V]
- HRPO's baseline comes from other questions with the same hop count (number of reasoning hops), across different seed prompts. Advantage = (reward minus the cluster mean) divided by the cluster standard deviation plus a small constant. No critic or value model is described. The paper says the hop count is only a grouping key; difficulty comes from solver pass rate. [V]
- The paper says it runs strictly on-policy without ratio clipping, because a single global baseline gave high-variance gradients across different question structures. [V]
- Why hop grouping helps, per the paper: it gives a baseline among similar-structure questions, which is more stable, and it removes the cost of extra candidate questions. The paper gives no deeper analysis. [V for the claim, S for the rest]
- Note: the abstract's "hop-grouped" HRPO is a different method from the HRPO in 2505.18454. Both use the acronym.

(3) Tasks and numbers (Table 1 and Table 2 are from the verbatim text)
- Datasets: NQ, TriviaQA, PopQA (one-hop); HotpotQA, 2WikiMQA, MuSiQue, Bamboogle (multi-hop). Metric: exact match.
- Table 1, average exact match: Qwen2.5-3B. Dr. Zero 0.326, Search-R1 (supervised) 0.327. Qwen2.5-7B. Dr. Zero 0.372, Search-R1 0.384. Dr. Zero is about level on average and ahead on some sets, for example NQ 3B 0.397 vs Search-R1 0.323.
- Table 2 (data-free baselines, 3B): SQLM* 0.233, R-Zero* 0.256, Dr. Zero 0.326. The paper claims 39.9% and 27.3% average gains over these two.
- Table 3: 3B reaches 0.326 by iteration 3; 7B peaks at 0.372 at iteration 2 and drops to 0.360 at iteration 3. [V]
- [S] Table 8: HRPO 3B average 0.326 vs GRPO 0.320. The summary says GRPO is better on Bamboogle (0.272 vs 0.200). I have not checked these table values directly.

(4) Unverified or unclear
- The full text beyond about 40% of the page is a model summary. Equation 2 (the full HRPO objective) and the full difficulty formula are not verified.
- Whether HRPO uses a critic is implied (no value model is mentioned), not stated outright.
- The summary's numbers from the appendix (GRPO comparison, KL coefficient 0, 50-step ablations) are unverified.
- The paper's own numbers conflict in places (for example, 3B NQ is 0.397, 0.382 and 0.381 in different tables), so single figures are not final.
- Limitations stated by the paper: gains plateau after 2 to 3 iterations, training is unstable from inconsistent token IDs across multi-turn steps, and reward hacking and bias are not addressed.
- Evaluation is limited to short-form QA with exact match. Results on open-ended research tasks are not shown.
- I did not open the GitHub code (https://github.com/facebookresearch/drzero) or the PDF.
- The YouTube video from the first task is still unread (consent redirect), so I cannot confirm which HRPO it means.
