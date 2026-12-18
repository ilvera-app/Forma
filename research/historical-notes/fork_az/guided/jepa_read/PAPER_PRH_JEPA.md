# Paper 1: Proving and Improving the Platonic Representation Hypothesis with JEPAs

- Authors: Randall Balestriero (Brown), Yann LeCun (NYU, AMI Labs). arXiv 2610.39302v1, 29 Oct 2026. 37 pages.
- Code: github.com/galilai-group/prh-proof (built on "stable-pretraining", LeJEPA loss with SIGReg).
- Local copy: pdf/prh_jepa.pdf, text: prh_jepa.txt (read in full: main text, proofs A, setup B, extra results C).

## 1. The question
The Platonic Representation Hypothesis (PRH, Huh et al.) says: models trained on different kinds of data (images, text) grow toward the SAME picture of the world as they scale. That was only an observation. This paper asks: WHEN do separately trained models provably learn the same representation?

## 2. The core idea in plain words
- A JEPA learns from "positive pairs": two inputs it is told are views of the same thing. It pulls their embeddings together, and an anti-collapse term (whitening / SIGReg) stops everything from collapsing to one point.
- With that kind of anti-collapse, a JEPA learns the top eigenvectors of the GRAPH its positive pairs draw on the world (a spectral embedding, like Laplacian eigenmaps).
- So what a JEPA learns is fixed by ONE thing: which world states its positive pairs connect.
- If two models (any modality) connect the SAME world states, they solve the same math problem in different coordinates, so they learn the same embedding up to one rotation.

## 3. Good views vs bad views (the key distinction)
- GOOD views: two different observations of the same scene (two photos of one scene, two captions of one image). They share only the scene, so the model learns the scene and ignores each observation's private details ("nuisance": word choice, viewpoint).
- BAD views: two corruptions of ONE observation (two crops of one photo, two maskings of one sentence). They share the nuisance too, so the model spends embedding dimensions on the nuisance, which no rotation can align with another modality.
- Next-token prediction (how LLMs train) is shown to be a JEPA with bad views: its pairs are a prefix and its continuation inside one document. That is why LLMs align with vision only slowly, through scale.

## 4. The results (theorems)
| result | what it says |
|---|---|
| Lemma 1 | an injective rendering only changes coordinates; the objective is the same problem on world states |
| Theorem 1 (Platonic Representation Theorem) | if all modalities share one positive-pair law and the minimizer is unique up to rotation, all encoders equal one world embedding up to a rotation each |
| Proposition 1 | for whitened MSE JEPAs, the minimizer is the spectral embedding of the positive-pair graph, unique up to rotation WHEN there is a spectral gap (mu_k > mu_k+1) |
| Theorem 2 | if positives differ, misalignment is bounded by (kernel difference) / (eigengap). Directions with big gaps align; tail directions need not |
| Proposition 2 | k pairs in general position fix the rotation (orthogonal Procrustes); unpaired first/second moments cannot |
| Theorem 3 | every embedding direction spent on modality nuisance is lost for alignment: error >= 2k(1 - min scene-explained fraction). Needs NO spectral gap |
| Proposition 3 | good views learn a function of the world state only; bad views spend r directions on nuisance when the corruption keeps nuisance more than the k-th world direction |
| Theorem 4 | views AND data together set the "induced world kernel"; bad views get their kernel from data density, good views fix it by design |
| Proposition 4 | next-token prediction has the form of a JEPA (prediction term + log-partition anti-collapse), identified only up to an invertible linear map, not a rotation |

## 5. Experiments (all CPU-unrelated, GPU scale)
- Flickr30k: text JEPA (small BERT, 33M) with caption views (good) vs masked spans (bad) vs next-token, against a separately trained image JEPA. Good views align best on every metric, in every seed (R@1 .044 vs .027 vs .021).
- Measured nuisance: the scene explains 80% of the good-view embedding vs 66% (bad) and 61% (next-token).
- The knob that matters most: TRIMMING each view (keep only part of the caption). Whole captions as views lose a quarter of the alignment. Masking, batch, width barely matter. Gradient clipping prevents collapse.
- Web scale: texts of up to 940M web images. A 109M good-view text JEPA beats every LLM tested (up to Qwen2.5-72B, Llama-3-70B) on the PRH benchmark (.184 vs .154).
- "42x fewer samples": a good-view JEPA reaches with 21.6M samples the alignment next-token reaches with 900M, on the same corpus.
- A scaling law: alignment grows linearly in log(samples), faster with a larger fraction q of good views; it predicted 85 unseen runs within seed noise (it fails far outside its range).
- Applications: an image captioner where the ONLY part fitted on image-caption pairs is one rotation (CIDEr .838 on COCO); with zero pairs, the rotation can be found from geometry alone, beating pair-free results of LLMs up to 8B.

## 6. The authors' own limitations
- The theorems are idealized: finite world, injective renderings, population optima, uniqueness up to rotation. No experiment meets Theorem 1's hypotheses exactly.
- Uniqueness is proved for second-order anti-collapse, not for LeJEPA's SIGReg (used in the experiments).
- Good views need to know which observations show the same scene. On web data, two of three texts were written by an image captioner (LLaVA with a CLIP vision encoder), so distilled image-text knowledge enters there. Without it, good views reach .060 vs .107.

## 7. What it means for our project (main session reading, PROPOSAL)
- The paper's central claim is exactly the owner's wish: learn WHAT something is (the world state), not HOW it is written (the nuisance). Next-token prediction = learning how to type it.
- For code: a "world state" = a behaviour (what the code does). "Good views" = two DIFFERENT programs with the same behaviour (different algorithms, styles, languages). "Nuisance" = syntax, variable names, algorithm choice. Bad views = masked copies of one program. Next-token = how LLMs learn code.
- Prediction from Theorem 3 / Prop. 3: an encoder trained on same-behaviour program pairs should spend its embedding on behaviour, not syntax; next-token or masked training should spend part of it on syntax.
- BUT read paper 2 first: pairs of "same behaviour" are exactly "same-state pairs", where the uniqueness part becomes empty.
