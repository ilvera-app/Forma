# Checkpoint 03 · Plan before scoring

A transformation should predict an actual new value, not just whether something changed. Ask whether a reusable operation can be induced from demonstrations, how often it fails outside them and whether two induced operations compose. Keep all solutions provisional. This study tests a learner with human-specified biases, not autonomous invention of those biases.

## String track · original stored outputs

Use the first 32 PROJ2 calls to fit, next 16 as an acceptance check, next 128 for test. Select functions by training only. Require 32 unshortened string outputs, at least four distinct and at least four changes from the input. All later unexpected outputs, unsupported cases or errors count as misses. Compare copying the input, most frequent output, nearest demonstration by edit similarity, and a fitted character transducer. Supply sequence alignment, copying and local context. Learn replacement text from examples without supplying trim, case or language rules. Include a shuffled association control. Report exact output, success on changed outputs never seen in training, and complete success across the test. Show the risk of accepting a solution that passes the 16 checks. Repeat with a richer training budget on a separate later test slice only if labelled exploratory.

## Numeric track · restricted interpreter

Run the archive's lifted functions on real numbers in the restricted PROJ2 interpreter, not external services. Use 16 small distinct values for fitting. Keep functions with finite, nonconstant numeric responses on all training calls, with at least four different outputs and at least four changes. Test direct copying, nearest observed output, interpolation and short mathematical expressions composed from x, small constants, arithmetic, negation, absolute value and rounding. Count how many fit exactly and survive validation, ordinary unfamiliar inputs and larger or boundary probes. Record supplied operations and size limits. Use strict equality including signed zero. This is a new domain of inputs for a corpus of mostly text utilities. Results describe the interpreter only.

## Composition

Construct previously unseen pairs of distinct string functions from different packages, selected without looking at test answers. Run their composition in the interpreter on 32 held-out inputs. Require the original single-stage archive match on the visible training and check inputs as a guard. Do not give the second learned stage the correct intermediate when measuring end to end. Separately measure intermediate accuracy, performance with the correct intermediate, exact final values, masking of earlier errors and nontrivial cases where both stages change the value. Compare with simple copy and nearest-example chains. Report any discrepancy with archived first-stage results. These are deliberately composed tasks, not naturally occurring project dependencies.

No global fitting across projects. Each function is an independent few-shot problem in a previously studied archive. Distinguish tested agreement from formal proof. Keep failures in the denominator after eligibility. Report bias, implementation effort, and what would make us change direction.
