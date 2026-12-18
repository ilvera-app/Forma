# Parked arithmetic subtest

This is one possible test of representation growth within the [shared representation checkpoint](../README.md). Its local thresholds do not define that checkpoint. The transfer implementation is an unrun draft. The new validation and test files were not fetched or scored.

A teacher isolated five integer operations from earlier project data and generated 32 examples per operation. The learner received anonymous pairs and results. Its supplied actions were addition, subtraction, multiplication and floor division. No tree with at most two binary operations over the two input variables matched the remainder examples. Enumeration at size three recovered a − b × floor(a / b). This is a new combination of supplied actions. We gave the learner the operation boundary and the examples.

The first direct negative-divisor solver check timed out. The [revised proof](proof.py) establishes the positive case and shows that simultaneous sign reversal negates the result, covering integer floor remainder for all nonzero divisors. See [discovery](discovery.txt), [proof log](proof-results.txt) and [saved version](verified.json). This does not demonstrate autonomous discovery of a missing concept in a project.
