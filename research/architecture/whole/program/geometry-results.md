# How a correct first derivative hid a broken second derivative

14 December 2026 · [Proposed calculation](practice-geometry.md) · [New recurrence](geometry.py) · [Direct comparison](geometry-check.json) · [Minimal test](differentiation.py)

The first attempt to check information-based scheduling exposed invalid second derivatives in the earlier [program scoring routine](relation.py). It used a very negative finite value for forbidden or unreachable states. The score and its ordinary learning gradient can be correct while differentiating that gradient fails. On this installation the second derivative of the following expression at zero was not finite.

$$f(t)=\operatorname{logaddexp}(t-10^6,0).$$

Mathematically the second derivative is $p(1-p)$ with $p=1/(1+\exp(10^6-t))$. It is smaller than the tiniest positive representable value here. The expected rounded result is zero. The first attempt used a one-sided test with a constant on the extreme branch. That limited probe passed. Differentiating the extreme branch exposed the error. This behavior was measured with the installed PyTorch 2.15.0 CPU build, without a claim about other releases.

**Reproduction.** The nine neural questions in [the check](geometry_check.py) all had non-finite second derivatives through the old calculation. A separate [test](differentiation.json) on 12 batches of 17 training examples reproduced invalid second derivatives in every batch. Their first gradients agreed with an independent implementation within 7 × 10⁻¹⁴. The original fits and first schedule used ordinary first derivatives. There is no evidence here of a failed earlier optimization. Those results remain pinned.

**Repair.** Use explicit means and covariances of the projected neural derivatives in the new teacher. Verify each against enumeration of 14,722 legal programs on small synthetic inputs and another 2,506 alternatives on the nine neural questions. Include all 878 final-layer parameters via 16 common directions. The largest covariance discrepancy was 1.29 × 10⁻¹³ or less. Independently replace two-argument addition in log space with a single reduction of stacked terms. The [replacement](differentiation.py) matched direct moment propagation to within 1.4 × 10⁻¹² on the separate neural test. Reject non-finite values before planning practice.

Future training that needs second derivatives can use the checked reduction within this numeric range. None of these checks establish that the local Gaussian model accurately predicts what further training will improve. That is the purpose of the separate comparison with equal practice.
