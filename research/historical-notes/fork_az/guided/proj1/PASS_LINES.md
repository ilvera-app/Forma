# PROJ1 pass lines (written 2026-12-10 13:35, BEFORE any result)

Goal: a demo pipeline on WHOLE real packages: read -> project-wide checks -> project edit as a wish -> verify, with wall times.

## Package choice (fixed rule, before results)
From fork_az/guided/pred1/data.pkl: packages with >= 8 functions and >= 90% of functions exact in LIFT2 (status2.pkl).
Pick 6 string-type packages (names/sources about strings/case/text), preferring ones whose units share helpers.
A package that crashes the pipeline still counts as processed = NO.

## Inputs (all fixed before results)
stored 480 (data.pkl) + fresh 200 (LIFT2 fresh_inputs.json) + adversarial 1,837 (LIFT2 adv.json = CLEAN3 gen3 strings) = 2,517 per function.

## Lines
| id | line | pass if |
|---|---|---|
| P1 | packages processed end to end (read, check, edit, verify, time) | >= 5 |
| P2 | READ exact: lifted IR output == real code output on ALL 2,517 inputs | >= 90% of functions of each package |
| P3 | RE-EMIT: JS emitted from the IR == IR on all 2,517 inputs | 100% of exact functions (any miss = FAIL) |
| P4 | CHECK: real issues found, each CONFIRMED on the real code under node --permission | >= 1 confirmed issue per 2 packages (>= 3 for 6) and 0 issues reported as confirmed that the real code does not show |
| P5 | EDIT: 0 unintended behaviour changes | functions outside the predicted affected set are identical on all inputs; affected functions change only where the wish allows (see spec per wish) |
| P6 | EDIT: the wish is really done | the targeted inconsistency/property check gives 0 hits after the edit, and >= 1 function really changed |
| P7 | EDIT re-emit: edited JS (emitted and, where possible, patched real source) == edited IR | on all inputs, 100% |
| P8 | TIME: edit + verify wall time | < 60 s per package |
| P9 | read and check wall times | reported (no line) |

## Wish rule (fixed before results)
Per package ONE wish, chosen automatically in this order:
1. if the checks found a confirmed issue class that has a generic IR fix, the wish = "fix that class everywhere in the package":
   - "ASCII-only letters": regex classes [a-z] [A-Z] [a-zA-Z] (in helpers or functions) -> Unicode letter classes (+u flag).
     Spec: outputs on inputs with only ASCII characters must NOT change; changes only on inputs with non-ASCII characters.
   - "throws where siblings return": add a guard so the function returns what its siblings agree on for that input kind.
     Spec: outputs change ONLY on inputs where the old function threw.
2. else: "change a helper's contract": the helper used by the most functions gets a concrete new contract; callers follow by the
   BLUR1 rule (recheck if contract changed or callee values changed). Spec: functions not reaching the helper unchanged on all inputs.

## Honesty rules
- Never round a failure into a pass. A crash or time-out counts as FAIL for that item.
- Everything hand-written is listed in the report (property list, rewrite rules, wish choice).
- NO LLM timing is measured in this run unless stated; any comparison to LLMs is NOT measured.
- Third-party code runs only under node --permission (read-only, no child processes, cleared env, network blocked).
