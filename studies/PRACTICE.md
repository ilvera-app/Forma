# Can an engineer work from project tests without hand-entered examples?

15 December 2026 · [Full plan](../PLAN.md)

Use the 144 published practice test modules at the pinned [Exercism Python revision](https://github.com/exercism/python/tree/944fb2e40c176e485afb3ba048a78f730282165f/exercises/practice). [Exercism license](https://github.com/exercism/python/blob/main/LICENSE). Keep local copies of test data with attribution. Download no solution or implementation. Never import or execute outside files on the host. A few file names, import forms and assertion method counts were checked to establish the interface. No exercise-specific programming rule, training or lexical mapping.

## Separation

Begin with every practice test file. Independently collect direct, unaliased functions imported from the corresponding missing module and called in simple equality tests. Use ordinary test methods consisting of a single direct self.assertEqual or self.assertListEqual assertion with literal positional inputs and a literal target. Python tuples, complex structures, context-dependent values, optional parameters, macros and exceptions stay outside the measured interface. Exclude functions without consistent arity or outputs. Keep at least three different public inputs and two private ones. Choose the most supported eligible function, breaking ties by function name. Sort distinct inputs by a fixed digest of arguments, include at most 18 and roughly 60% publicly and no more than 64 later. Assign all occurrences of identical arguments to one side. Preserve extra exclusions. Record every selection before making any predictions.

## Request

Start with only a test module. Keep its file name, the relevant import and the original source for selected test methods in their test class. Remove all later methods, solutions and related implementation examples. Each prompt names the desired function and requests its implementation from the project tests. The model must recover the output location from the project itself. Explicitly allow a new module in a preview. Support for conventional test names and import spelling is an authored part of the interface. Supply no output path, mapping, target values in the prompt, specific algorithms or checkout changes. The test module is protected. The project is a stripped test fixture from a public exercise. It is not a full checkout.

Run one ordinary proposal and one integrated session independently in new histories. Cap each search at 1,536 evaluations. A session can try a second search, collect local evidence and review its result. Charge all extra computation. Disable no default interpretation or verification checks. Record earlier holds, revised proposals, time and memory checks, program scope, exact recovered file location and whether original tests stayed untouched. No training on either group of observations. Use caller names as ordinary request text only.

## Test

Commit decisions for both variants across all exercises before scoring. Require the exact generated file at the expected relative path. Measure it on every public and held literal case in a fresh guest, with strict output types including booleans. Report the full population, exclusions, proposals, public agreement, held agreement, incorrect suggestions and nonanswers. No untested inference from empty cases. The hidden file can be used to score only. These partial test suites support diagnostic comparison, not a platform benchmark or assurance of arbitrary project performance.
