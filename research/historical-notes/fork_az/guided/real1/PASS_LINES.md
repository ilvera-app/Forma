# REAL1 plan and fixed sample sizes (written 16:13, BEFORE any result)

Purpose: measure facts about real JS code. No system is improved. Third-party code runs ONLY under
`node --permission` (read-only fs on the pool + this folder, no child processes, cleared env, network modules blocked).
BelowNormal priority, at most 3 node processes.

## Data
- C (census, NEW): packages already installed on disk in AI/night2/a/pool/p*/node_modules (top-level package dirs,
  deduped by name). Random sample of 200 packages (seed 11). Per package: every exported function (module and .default,
  keys down to depth 2, like g2 dump), capped at 30 per package (sorted by name, deterministic shuffle seed 11).
  NO filter on behaviour, name or type. A package that fails to load = "package load fails" (counted as packages).
- S (string corpus, EXISTING): pred1/data.pkl, 10,109 verified one-text-input functions with real outputs on 480 inputs.
  Known bias: already filtered to "runs alone on one string" and exact duplicates removed inside each chunk of ~80 packages
  (g2: 29,692 exports -> 21,863 unique). S is used only for Q3/Q4 and as a second fingerprint set; never for Q1.

## Inputs (fixed before running)
- Global pool G = 64 argument tuples (3 args each), mixed types (strings incl. unicode/empty, numbers incl. 0/-1/NaN/big,
  booleans, null/undefined, arrays of numbers/strings, plain objects, a callback). Same for every function.
- Type-guided set T = 16 tuples per function, from the parameter names and how the source uses them
  (.length/.toUpperCase -> string; .map/.forEach/.push -> array; + - * / Math -> number; p( -> function; p.x -> object).

## Q1 runnability (on C)
Two modes per function: M1 = call the export with the module loaded (module context available);
M2 = ISOLATED: compile only the function's source text in a fresh vm context with just JS builtins (no require/module/
process/window), call it there (SLACC-like).
- runnable = returns (no throw, no timeout 300 ms/call, not a Promise) on >= 1 of its 80 calls (G + T).
- strict runnable = returns on >= 25% of its T calls.  informative = >= 2 different outputs.
- Failure reasons from the dominant error: free variable (split: module system / browser global / node global /
  other helper or closure variable), needs `this`, class (needs new), async (Promise), timeout, source not compilable
  alone (native/bound/method text), input shape (TypeError etc. on all inputs).
- Line R1 (reported, compare SLACC 78% Java): M2 runnable %, M1 runnable %. No pass/fail line (pure measurement).

## Q2 fingerprints
- Fingerprint = exact outputs (incl. throw = X) on the 64 G tuples (C, M1 informative functions) or on the 480 inputs (S).
- Groups = identical fingerprints. Report functions, groups, groups with >= 2 members, share of functions in shared groups,
  and the same after collapsing identical source text (re-exports of one dependency).
- Hand check 20 random groups with >= 2 members that come from >= 2 different source texts (seed 5): up to 10 from C, rest
  from S. Label each "same behaviour" / "different". Precision line P1: >= 16 of 20 same (reported either way).

## Q3 concept frequency
- Rank-frequency of group sizes (C and S). Share of functions covered by the biggest 1% / 10% of groups. Log-log slope.
- Idioms: AST subtrees of S + C sources (acorn), node type + child node types, names/literals removed, plus called method
  names. Report idiom types, coverage by top 10/100/1000, slope. Also: share of functions whose idioms are ALL in the top 1000.

## Q4 probe cost
- Reference partition = all probes (64 for C, 480 for S). For k = 1,2,4,8,16,32,(64,128,256,480): 5 random probe subsets.
  Report false-merge pairs (merged at k, split at full) as % of merged pairs, and groups at k / groups at full.
- Also S at 240 vs 480 (does 480 itself look stable?).

Nothing here is moved after numbers. If something cannot be done in time, the report says so.
