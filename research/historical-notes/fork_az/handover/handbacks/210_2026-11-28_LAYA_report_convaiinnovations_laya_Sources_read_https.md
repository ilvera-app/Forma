time: 2026-11-28T09:44:43.206Z
source: agent-a53ae64490cf0bce9.jsonl
(helper output, saved verbatim; not owner text)

LAYA report (convaiinnovations/laya). Sources read: https://huggingface.co/convaiinnovations/laya (full page), https://github.com/NandhaKishorM/laya (first ~40k chars verbatim, rest only as a model-extracted summary, last ~22k chars unread), and the DOI https://doi.org/10.20944/preprints202611.0781.v1, which redirected (302) to https://www.preprints.org/manuscript/202611.0781/v1, which returned HTTP 403, so the paper was NOT read. Retrying would fail the same way. Quotes below are short, since the sources are non-preapproved.

WHAT IT IS
- A "non-autoregressive System 1 decision model" (HF card). Input: a state (text, email, ticket, JSON) plus typed questions. Output: typed answers with probabilities, a prediction set, abstain, unbound and route flags. It does not generate text.
- Question types: choice, score (ordinal), noul (yes/no probability).
- Decision mechanism, per the card: each candidate answer is a "valley" and the input is a "particle" that "rolls and settles in one" pass. This is a metaphor; the paper that would define it was not readable, so the mechanics are unverified. The HF card's architecture section says the English checkpoint is a ModernBERT-large encoder (395M) with a from-scratch head (2 transformer layers, option-marker scorer, act/escalate head), and that options are scored at their own [MASK] tokens.
- Newer "0.5" engine (vegaml, via `laya.Agent()` default): a frozen reader from 0.8B to 27B with a small decision engine on top. GitHub code shows the default reader as Qwen/Qwen3.5-0.8B. The HF card does not describe this engine's internals.
- Training: RLCD, RL "against strictly proper scoring rules" with REINFORCE + group-mean baseline (GRPO-style). Multi-turn uses TD(λ=1.0).

SIZE AND FILES
- Params: HF metadata shows "0.4B params", F32 and F16 tensors, Safetensors. Card text: "421M total" for the English checkpoint, "322M" for laya-multilingual (mmBERT-base), 421M for laya-typed-decisions.
- File sizes: HF single-model section says "English root (~808 MB)", "100+ languages (~647 MB)". GitHub summary says setup script fetches all three checkpoints at "~2.3 GB" total.

LICENSE
- Apache-2.0 for weights and the `laya` package (HF metadata and card).
- Continuous learning (`laya.Learner`, `laya.Escalator`, `laya.vllm_teacher`) needs `vegaml-learn`, PolyForm Noncommercial 1.0.0. Commercial use needs a paid licence from embedding.in. The HF card states this explicitly; the card's own header line calls it "commercial-use" tagged.

TRAINING DATA
- Little is disclosed. Card: the English checkpoint's typed-decisions eval is 2,000 decisions across four workflows, with a 400-case set. The "fine-tuned" checkpoint was trained on that benchmark's own training split (card). GitHub summary (model-extracted, from unread-by-me parts): "English checkpoint's training mix includes AG News and BoolQ". Base pretraining corpus is not described. The "600 generated examples" per template in the continuous learning test are synthetic.

INTENDED TASKS
- Triage/routing, classification, guardrails/moderation (prompt-injection gate), email triage, schema-driven extraction, confidence-gated automation. The card says it is for structured decisions, not generation or open Q&A. Not designed for code or reasoning tasks; no code benchmarks are reported.

BENCHMARK NUMBERS (as given by the authors; all self-reported)
- Typed-decisions (2,000 decisions): fine-tuned laya-typed-decisions "0.766"; base laya "0.362"; laya-multilingual "0.342"; majority-class "0.461"; Jev 1.13.0 "0.727" (published, not measured by authors).
- Routed comparison vs Jev 1.13.0: AG News "0.950" vs "0.910"; DAIR Emotion "0.595" vs "0.480"; Banking77 Jev "0.870" vs Laya "0.425"; ECE "0.081" vs "0.246"; p50 latency "32.8 ms" vs "236–276 ms".
- Speed on a Tesla T4: laya 1 question "39.5 ms"; multilingual "32.8 ms"; 10 questions batched 158.6 ms vs 72.3 ms.
- MASSIVE intent English: laya "0.783"; XNLI English "0.860". Languages usable (>3x random): "23 / 51" (English) and "45 / 51" (multilingual). The GitHub summary says "48 of 51" for multilingual, which conflicts with the card's "45 / 51". Noted, not resolved.
- Continuous learning (Learner): "84.7%" day one, "96.0%" after 120 answers; Jev 1.14 "89.5%" day one, "92.6%" at 120. Banking77 (4B reader, learning from a stream): laya "87.5%", Jev "79.4%" as shipped. Across readers (50,676 records): 0.8B 76.5%, 4B 79.1%, 27B 81.1%.
- The card itself concedes Jev leads on zero-shot public suites and on Banking77 at default settings.

FINE-TUNING
- Yes. Card: `laya.train` / `finetune()` and `TrainConfig` (GitHub summary), plus a Kaggle notebook (2x T4): notebooks/laya_finetune_typed_decisions_2xT4_kaggle.ipynb. Lightweight alternative: `agent.fit(csv or list, questions=...)` fits a small logistic head per question on frozen features, then `agent.calibrate`/`save_calibration`. Card: 89 s to fine-tune on 300 rows on a 9 GB GPU; the same rows take 34 s on 8 CPU threads for `fit`-style learning.

CPU
- Yes, with caveats. Card: learning on "8 CPU threads, with no GPU (0.72 s an answer, 6.4 GB of RAM)". GitHub summary: device order CUDA → MPS → XPU → CPU; one 4-question call on laya took 453 ms on an Intel Mac CPU. Card lists CPU latency for Router preload as "193–464 ms (CPU)". Windows is not specifically documented in what I read; the GitHub page has `start.bat` and `setup_laya.sh`, `setup_laya_linux.sh`, `setup_laya_macos.sh`, so Windows install is likely via `pip install laya`, unverified.

UNVERIFIED OR SUSPECT CLAIMS
- All benchmark numbers are the authors' own, measured on their setup, and not independently reproduced. The Jev comparisons are against published or third-party figures the authors did not measure (they say so).
- Card says base checkpoints are near chance on typed-decisions zero-shot. The headline 0.766 comes from a checkpoint fine-tuned on the same benchmark's train split, so it is not zero-shot.
- Banking77 numbers are contradictory within the page: the Jev-comparison table says Laya 0.425; the continuous-learning section says 87.5% after learning. Different setups, but easy to misquote.
- Khmer example: card says "0.000 accuracy at 0.952 confidence"; GitHub summary says "0.705 as served". Unresolved.
- Marketing-style or unsupported language: "physics, not text generation", "mathematically calibrated probabilities", "nothing to hallucinate", "beats the 0.735 teacher ceiling", "7.8× faster", "3× better (post-temperature)". Calibration is only good after per-deployment temperature fitting: card says base ECE is over-confident (mean ECE 0.466 → 0.081 after refit).
- "Nothing to hallucinate" is a strong claim for a classifier that always outputs a label from a fixed set.
- The "particle/valley" decision mechanism and the vegaml engine are only described by metaphor on the pages I read; the paper was not readable.
- Vendor interest: author runs a paid service (Studio, embedding.in) and a noncommercial-licensed companion package; this is a sales-oriented page.
- Linked resources not fetched: GitHub repo (partially read), docs site https://nandhakishorm.github.io/laya/, Live demo https://huggingface.co/spaces/convaiinnovations/laya-demo, BENCHMARKS.md on GitHub, and a Dev.to write-up. Name only; not fetched.

URLs read: https://huggingface.co/convaiinnovations/laya ; https://github.com/NandhaKishorM/laya (partial; remainder model-summarized) ; https://doi.org/10.20944/preprints202611.0781.v1 (redirect, 302) ; https://www.preprints.org/manuscript/202611.0781/v1 (HTTP 403, not readable).
