# Night1/b pass lines. Written before any result was produced.

## Test A: "self-invented tasks from near-laws" (proposal)
Assumption: a machine can invent its own REAL tasks from running code: a law that holds on almost all
inputs (>=90%, not 100%) points at a real bug.
Data: bd3 clean bugs whose changed source files are plain .js/.cjs/.mjs. Parent code vs fix code.
Inputs: edge values + literals from the PARENT's tests only. Same inputs for both. Generous: changed file is given.
Law templates are fixed and generic (written before looking). Near-law = applicable >=30, holds >=90%, >=1 violation.
REPAIRED = near-law on parent, and on fix its violating inputs are a strict subset, at least one violator now holds.
REVERSE (control) = exactly the same with parent and fix swapped.
testable = bug where >=1 function exported in both got >=30 inputs without throwing, in both.
PASS A1: bugs with >=1 REPAIRED law >= 15% of testable.
PASS A2: REPAIRED bugs >= 3 x REVERSE bugs, and sign test over bugs (only-repaired vs only-reverse) p < 0.05.
PASS A3: A1 at >=10% and A2 still hold when the plain "no internal crash" law is removed.
Hand check: look at up to 20 repaired bugs; a repair counts as REAL only if the broken inputs are what the fix subject/diff is about.
Anything else = FAIL.

## Test B: "change language written in behaviour, not in code" (proposal). Written before looking at any parent/fix output.
Assumption: a real fix changes behaviour on a part of the input space that one simple guard describes, and the new
output follows one simple rule built from behaviour that already exists. (J1 syntax language reached 8% of real fixes.)
Data: the same parent/fix outputs on 300 inputs from test A.
REACHED = bug where some export's output differs on >=1 input (nondeterministic functions dropped).
JUDGEABLE = reached, and each differing function differs on >=3 inputs (fewer cannot be told apart from luck).
Rules (one per function, all differing inputs): same constant; same error class; new = first argument; new = old
output after one of lower/upper/trim/negate/abs/to-string/to-number; new = old with one fixed substring removed;
new = fixed prefix or suffix + old; new = another export's old output on the same input.
Guard (one per function): one predicate or one pair (AND) from a fixed list on the arguments that is true on
exactly the differing inputs. EXPLAINED = every differing function has rule AND exact guard.
Control: same count of "differing" inputs picked at random, the real new outputs shuffled onto them.
PASS B1: EXPLAINED >= 30% of judgeable bugs.
PASS B2: EXPLAINED >= 3 x control.
Note fixed now: even a pass is only on fuzz inputs, not on the repo's failing test; the ceiling over all bugs
(explained / testable) is the number to compare with J1.
