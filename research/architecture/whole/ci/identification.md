# Why a good ordering can give a bad explanation

The [monotone fit](anchor-dev.json) reached .905 for ordering, .560 for discriminating changes and .0830 Brier loss. A simple sum of history, size, names and the average historical departure reached .929, .712 and .0880. The regularized optimizer converged. The [learned coefficients](anchor-models.json) show it essentially chose a history and name correction. Extra training examples alone had little effect on development. The proposed learned improvement failed here.

## Identifiability

A score for a proposed change $x$ and a check $t$ can be written

$$s_{xt}=\alpha_t+\beta_x+\gamma_{xt}.$$

A loss that only compares checks within the same change cannot learn $\beta_x$. Add any constant to all scores of a change and every one of those comparisons remains identical. The comparisons in the second task cancel $\alpha_t$ instead. For any two changes, unobserved shifts can reverse every comparison while leaving all check orderings unchanged. This is a general obstruction to transferring task-only feedback. Calibrating on absolute outcomes can break the invariance, but a large project shift can swamp estimates from rare events. No identity justifies automatically treating a score learned for one direction as a calibrated forecast in another.

## One final development comparison

Use two terms trained from the original observations. Keep history as an offset. Estimate the within-job residual by contrasting failures with passing tests in the same execution. Independently estimate the shift of a change from the event that any check failed in its job. Do not feed the model the pairing or any labels for the second task. This wider event is the extra source of supervision. Test an ablation of each term and a deliberately wrong association. Use a short regularized model, constrain size and direct name evidence to be monotone, count project families equally and preserve all previous controls. Record the resulting score as an ordering statistic. Its sigmoid is an experimental probability, without proof of calibration. This is the last candidate before freezing the project trials. Test the final candidate even if a simple combination remains the better choice.
