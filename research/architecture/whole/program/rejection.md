# Exact mathematics did not make this a better teaching schedule

14 December 2026 · [First findings](practice-dev.md) · [Second proposal](practice-geometry.md) · [Numerical repair](geometry-results.md) · [Second evaluation](practice-geometry-dev.json)

**Reject this teaching update.** Projected information about likely parameter changes can be computed without asking for labels. That failed to translate into better average learning for the measured cost. Keep the bitwise replay, effect comparison and independent promotion rule. Do not spend this much computation estimating influence for this reader.

| Selection | Exact programs | Exact effects | Programs with multiple restrictions |
|---|---:|---:|---:|
| Unchanged reader | 77.68% | 86.05% | 65.58% |
| Simple entropy | 79.79% | 87.58% | 68.46% |
| First proposed schedule | 79.81% | 87.79% | 68.14% |
| Total curvature | 79.53% | 87.27% | 69.16% |
| Predicted influence | 79.67% | 87.35% | 69.27% |
| Entropy using the same overall compute | **80.40%** | **88.00%** | **69.50%** |

The new teacher assessed 41,214 inputs for each of five initial models. Its local prediction of information gain concerns a 16-dimensional perturbation under a Gaussian update. The student trained the full model with a nonlinear optimizer. The two need not agree. The new teacher cost an average of 72.00 CPU seconds in selection and 22.20 in training. Ordinary entropy spent 11.94 and 82.28 seconds. It used the same number of newly requested labels and repeated existing observations. It completed an average of 1,166.4 minibatches compared with 320.

The two decisions were measured together on 8,421 development questions. The paired 95% resampling ranges for the proposed teacher minus longer entropy practice were −0.99 to −0.48 points on interpretation and −0.90 to −0.40 on impacts. It won both in none of the five seeds. The simpler approach uses the same amount of CPU better here. Neither score advances the earlier program or general learning gate. These models remain candidates in the sealed official comparison.

The new [student training loop](pupils_geometry.py) first matched the old entropy update bit for bit in every seed. All three new variants and the entropy baseline were repeated at their recorded step counts on seed 1127. Every parameter and recorded development validation result was reproduced. The [scheduler](influence.py) saw only training observations before sealing each schedule. The [grader](evaluate_geometry.py) retains both the actual answers and full transfer comparison privately. No candidate changed the saved predecessor.
