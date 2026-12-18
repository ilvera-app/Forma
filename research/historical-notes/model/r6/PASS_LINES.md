# R6 PASS LINES (written BEFORE the final runs; never changed)

Setup: 2 real repos (es-toolkit, just), 6 module groups (es-toolkit math / string / array; just number / string / array).
Unit = one function at one number of arguments. Generic T is read as number (T[] = number[]).
Classes (every unit lands in exactly one):
 - found: every exported function with a body (es-toolkit) or every overload arity (just).
 - readable: declared types are number/string/boolean/list of those, no callback, AND the black-box READ finds: no throw on any question, same answer twice,
   one result kind, no huge-size slowness.  (Throwing on any question = "errors are not in the core" = can't, as in real1.)
 - built by the loop: the whole-project loop + learned decoder (m16c run14 loop, net_B) built a program that passes the loop's own check.
 - claimed built: built by the loop AND passes the AIMED check set of the check step (type edges, crossings, probed constants,
   plus the numbers/strings written in the original file; the checker may read the source, the builder never).
 - WRONG: claimed built, but the generated Python differs from the original JavaScript on ANY input of the FRESH set (random inputs, other seeds,
   no source literals; at least 3,000 per function; bit-exact incl. -0 and NaN).
 - proven: certify() of m13 (proven moves + sound prover) finds a proof that the built program equals the LIFTED original body (lift used only here).
 - tested-only: claimed built, no proof (reason named: could not lift / prover found none).
 - stage B (a labelled fallback, NOT the loop): the older enumerator builder of real1 on number/boolean functions the loop left open. Reported in its own rows
   and also in the totals, but always shown separately.

Lines:
R1. WRONG = 0 among claimed built (loop and stage B together). Also shown (not hidden): how many programs the loop built that the aimed check rejected.
R2. At least 50% of the readable functions are claimed built.
R3. At least 50% of the claimed built functions are proven.
R4. Every one of the found units is in exactly one class with a named reason; all numbers come from scripts (summary6.py); examples were looked at.
R5. Black box: READ, REBUILD (srv6.ts, edgegen6.ts, read6.ts, load6.ts, stageB.ts, run6.py, build_projects.py) never import or open the lifter, lifted.json, the source text
    or literals of the original. A scan script (scan6.py) prints 0 hits.
R6. Every claimed built program prints to Python and the module loads and runs; a print failure counts as a can't, never as built.
R7. Report has: 10-line summary, per-repo and overall table (found / readable / built / proven / tested-only / WRONG / can't with reasons), 5 before/after pairs
    (JS original vs generated Python; fewer if fewer were built, said so), limits, files, re-run.
R8. At most 2 processes at once; all of mine are stopped before the final reply; nothing outside model/r6 changed.
Words: PASS only if met as written; otherwise FAIL. No "partly".
