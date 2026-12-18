# real1 PASS LINES (written before the final run; never changed)

Setup: the 180 real functions of slice/lifted.json (number/boolean functions lifted from real TypeScript repos). READ = black box (calls only, parameter types
from the declared signature). REBUILD = long2/edge1 builder with the library of already rebuilt functions, ranker from behaviour. PRINT = Python + JavaScript.
CHECK = original (node) vs rebuilt (JavaScript in node, Python 3.12, core evaluator) + the equivalence prover.

R1. WRONG = 0 among built: for every built function, 0 mismatches against the original in JavaScript, Python and the core evaluator on all fresh check inputs
    (at least 3,000 per function; bit-exact incl. -0 and NaN; the check inputs come from separate code from the builder's questions).
R2. Every one of the 180 functions is in exactly one class: built, WRONG, or can't. Every can't carries a named reason from the list of missing parts
    (construct / type / size / time), never "unknown". Every number in the report comes from a script (summary.js).
R3. Black box: READ and REBUILD never read the function text beyond handing it to the runner, never read the lifted object or its constants.
    Checked by a script that scans read.ts, rebuild.ts and the files they import for the lifted object (`.obj`, `liftedToCore`) and for `row.src` use
    other than calling original(); 0 hits except the one allowed call.
R4. Printing: every built program prints to Python and JavaScript and runs; a print failure counts as a can't with its reason, never as built.
R5. Prover: 0 PROVEN-EQUAL contradicted by a test witness; 0 PROVEN-DIFFERENT among built (that would be a WRONG by R1 too). The proven share is
    reported (no line on its size).
R6. Must-fail control: mutants of the rebuilt programs (a constant +-1, lt/le swapped, add/sub swapped, eq negated) that the prover calls PROVEN-DIFFERENT
    from the original must be caught by the check inputs: 100% caught. Any miss is reported as a miss.
R7. Report contains: can't reasons ranked and counted; the gap list for all 8,435 real functions (from the metadata of slice/coverage_all.json, labelled as
    metadata, not run); the 5 rows the old lifter could not lift with their reasons; 5 examples original vs rebuilt Python; every WRONG with an example;
    how many rebuilt programs differ in structure from the original; mean time per function; proven share.
R8. Built share is reported honestly. There is NO pass line on it.
R9. At most 3 processes at once; all of mine killed before the final reply; nothing outside real1/ changed; nothing installed.
