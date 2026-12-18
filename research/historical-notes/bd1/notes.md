# BD1 notes: real-bug data for a learned bug-finder (web research, 2026-11-28)

Scope: web research only, nothing downloaded. Numbers come from papers, dataset cards and search
summaries. Each number has a "how sure" tag:
- [checked] = I read it on the paper's page, dataset card or abstract.
- [summary] = from a search-result summary that cites the source, not read by me in full.
- [memory] = from my own memory, NOT checked this session. Check before you rely on it.

## 1. Real-bug datasets

| Dataset | Lang | Size | Runnable / test-checked? | License | Download | Link |
|---|---|---|---|---|---|---|
| BugsJS | JS (Node, 10 projects) | 453 bugs [checked] | yes: each bug has tests that fail before the fix and pass after [checked] | not confirmed (check repo LICENSE) | small (git repos) | https://bugsjs.github.io |
| SWE-PolyBench | JS 1017, TS 729, Py 199, Java 165 = 2110 tasks [checked] | 2110 | yes, Docker + tests; Verified subset ~382-394 | see HF card | Docker images, many GB in total | https://huggingface.co/datasets/AmazonScience/SWE-PolyBench |
| Multi-SWE-bench | 7-8 langs incl. JS, TS | 1632 (v1) / 2132 (NeurIPS 2025) [checked]; per-language split not found | yes, Docker + tests, checked by hand by 68 annotators | see HF card | Docker images, many GB | https://huggingface.co/datasets/ByteDance-Seed/Multi-SWE-bench |
| Multi-SWE-RL | 7 langs incl. JS, TS | 4723 tasks, 76 repos [checked] | runnable, NOT checked by hand | see HF card | large | same project |
| SWE-bench Multimodal | JS (17 libs, visual) | 617 [checked] | yes (Docker, browser) | MIT-like (check) | large | https://www.swebench.com/multimodal |
| SWE-gen-JS | JS/TS (30 repos) | 1000 tasks from real PRs [checked] | yes | not stated | ? | https://www.swebench.com/post-260113-swesmith-javascript.html |
| SWE-rebench V2 PRs | many langs incl. JS/TS | 126,300 PR samples total [summary]; JS/TS split not found | pipeline makes them runnable; not all are | see HF card | large | https://huggingface.co/datasets/nebius/SWE-rebench-V2-PRs |
| TFix | JS | ~105k fix pairs (84.8k/9.5k/10.5k split), 52 ESLint error kinds, from 5.5M commits [checked] | no tests; "fixed" = ESLint warning gone | see repo | small (<1 GB) | https://github.com/eth-sri/TFix |
| Hoppity data | JS | 290,715 code-change commits [checked] | no | see repo | moderate | https://github.com/AI-nstein/hoppity |
| SemSeed data | JS | 3,600 inverted real fixes from 100 projects [summary] | no | see repo | small | (Patra & Pradel FSE 2021) |
| SecBench.js | JS (npm) | 600 vulns, each an executable Jest test (proto pollution 192, path traversal 169, cmd inj 101, ReDoS 98, code inj 40) [checked] | yes, runnable exploit | see repo | small | https://github.com/cristianstaicu/SecBench.js |
| GitHub Advisory DB (npm) | JS | ~7,840 reviewed npm advisories (Socket count, Oct 2026) [summary] | no; many link the fix commit | CC-BY-4.0 [memory] | small (JSON repo) | https://github.com/github/advisory-database |
| CommitPack | 350 langs | 4 TB total; JS row ~263 GB, ~5.4M commits (column headers unclear) [summary] | no | MIT card; repos are permissive | JS part far over 1 GB; can stream shards | https://huggingface.co/datasets/bigcode/commitpack |
| CommitPackFT | 277 langs | ~2 GB filtered [summary] | no | MIT card | ~2 GB total, JS part smaller | https://huggingface.co/datasets/bigcode/commitpackft |
| TSSB-3M / CTSSB-1M | Python | >3M single-statement fixes; ~1M cleaned [checked] | no; code not shipped, only pointers | see Zenodo | 266 MB to 5.5 GB files [checked] | https://zenodo.org/record/5845439 |
| PySStuBs | Python | 73,013 single-statement bugs, 23 patterns, 1000 projects [checked] | no | see Zenodo | small | https://zenodo.org/records/4470130 |
| ManySStuBs4J | Java | 153,652 single-statement fixes (1000 projects); 63,923 match 16 patterns [checked] | no | CC-BY [memory] | small | https://zenodo.org/record/3653444 |
| MegaDiff | Java | 663,029 diffs, 1-40 lines [checked] | no | see repo | few GB [memory] | https://github.com/ASSERT-KTH/megadiff |
| Defects4J | Java | 835 active bugs (v2) [memory] | yes, test-checked | MIT [memory] | ~1-2 GB with repos [memory] | https://github.com/rjust/defects4j |
| GitBug-Java | Java | 199 bugs, 2023 commits [memory] | yes, reproducible | MIT [memory] | large (Docker) | https://github.com/gitbugactions/gitbug-java |
| BugsInPy | Python | 493 bugs, 17 projects [memory] | yes | see repo | moderate | https://github.com/soarsmu/BugsInPy |
| PyPIBugs (BugLab) | Python | 2,374 small real bugs [checked] | no | see repo | small | https://github.com/microsoft/neurips21-self-supervised-bug-detection-and-repair |
| CVEfixes | many langs | v1 (2021): 5,365 CVEs, 1,754 projects, 5,495 fix commits; v1.0.8 (Jul 2024) covers all CVEs to 23 Jul 2024 [checked]; full DB ~50 GB [summary] | no | CC-BY-4.0 [memory] | ~50 GB full (too big; can collect your own small part with their tool) | https://zenodo.org/records/13118970 |
| MoreFixes | many langs | 33,573 unique CVEs (Jun 2026 version) [summary] | no | see Zenodo | large | https://zenodo.org/records/20702039 |
| NodeCB (Node.js concurrency) | JS | 57 real concurrency bugs; 2/3 are atomicity violations [checked] | partly (bug reports + fixes) | see paper | tiny | ASE 2017, Wang et al. |
| MUBench | Java | 90 API misuses (extended: 100; 73 real) [checked] | some | see repo | tiny | https://github.com/stg-tud/MUBench |

Note: there is no big JS/TS set of runnable, test-checked bugs. The big runnable ones are a few
thousand at most (SWE-PolyBench JS+TS 1,746; Multi-SWE-bench JS/TS part; BugsJS 453; SecBench.js 600).
The big ones (100k to millions) are fix commits without tests.

## 2. Ways to get many realistic bugs, and how well they carry over to real bugs

### Mining fix commits
- GH Archive / BigQuery github_repos / Software Heritage / CommitPack: all give commits by the million.
  Fix commits are found by message words ("fix", "bug") plus "small diff" filters. TSSB-3M did this
  for Python and got >3M single-statement fixes [checked]. TFix did it for JS from 5.5M commits [checked].
- Problem: commit messages are noisy (not every "fix" is a bug fix), and no tests. Still the best
  source of the REAL distribution.
- Cheapest for us: run `git log` on the exact libraries we migrate (and their npm dependencies). Same
  code style, same kinds of bugs, has tests. CPU-only, no big download.

### Self-supervised bug games (BugLab, Allamanis et al. NeurIPS 2021) [checked, ar5iv]
- Trained on 3.4k PyPI packages. On 2,374 real bugs (PyPIBugs): find+fix 26.4% (best) vs 21.2% for
  random-mutation baseline. Find only: 33.5% vs 27.0%.
- On real code: 1,000 warnings checked by hand, 19 were real bugs = about 2% precision (98% false alarms).

### Train on fake bugs, test on real ones (He, Beurer-Kellner, Vechev, ICML 2022) [checked]
- Detectors with ~90% accuracy on fake bugs had <10% precision on real repos.
- Real test set, precision / recall:
  - variable misuse: fake-only 3.4% / 35.4%  -> fake then real fine-tune 64.8% / 13.7%
  - wrong binary operator: 9.7% / 49.1% -> 52.3% / 44.0%
  - argument swap: 1.3% / 39.8% -> 73.7% / 5.7%
- Fine-tune used "typically hundreds" of real bugs (626 var-misuse, 872 binop) plus a LOT of correct
  code in natural ratio. More real data = more precision.
- This matches our own result: planted bugs alone do not carry over.

### RealiT (Richter & Wehrheim 2022) [checked abstract]
- Pre-train on mutants, fine-tune on real fixes (TSSB): "nearly doubles" finding of real bugs.

### DeepBugs (Pradel & Sen, OOPSLA 2018, JavaScript) [summary]
- Trained on fake bugs in ~150k JS files; 89-95% accuracy on fake bugs.
- On real code, of the top warnings checked by hand, 68% were true problems (102 mistakes found).
  Note: this is precision on the top-ranked warnings only, not over all code.

### SemSeed (Patra & Pradel FSE 2021, JavaScript) [checked abstract]
- Learns bug patterns from real fixes and re-plants them in new places, with name-aware choices.
- Seeds hundreds of thousands of bugs per hour; better than syntax-only mutation at reproducing real
  bugs; seeded bugs improve learned detectors. Exact numbers not found in what I could read.
  A 47-developer survey later found SemSeed bugs hard to tell from real ones [summary].

### SWE-smith (2025) and SWE-smith JS (2026) [checked]
- Python: 50k runnable tasks from 128 repos; training gave 40.2% on SWE-bench Verified.
- JS: 6,099 valid of 35,697 generated (17%), 74 repos. No training results for JS yet.

### BugPilot (2025/ICLR 2026) [summary]
- Bugs made by agents while adding features (accidental bugs) beat deliberately planted bugs
  (SWE-smith, R2E-Gym) by >4% in fine-tuning. Supports: "accidental" bugs look more real than planted.

## 3. What real bugs look like, and which detectors work

### Most common kinds (measured)
- PyPIBugs (2,374 real small Python bugs): wrong variable 53.8%, wrong comparison 17.1%, argument
  swap 11.9%, wrong and/or 8.1%, wrong literal 3.7%, wrong arithmetic op 3.4%, wrong assignment 1.9%
  [checked]. (Note: this set only has kinds the tool could look for.)
- ManySStuBs4J (Java): top patterns are "Change Identifier Used", "Wrong Function Name",
  "Change Numeric Literal". About 1 such bug per 1,600-2,500 lines [checked].
- MUBench (API misuse, Java): missing condition 48 (missing null check 25, missing value/state check 21),
  missing method call 30, redundant call 13, missing exception handling 10, redundant condition 6
  [checked]. So "something is MISSING" is the biggest group.
- Node.js concurrency (57 bugs): two thirds are atomicity violations (a check and an act are split
  across async steps) [checked].
- C/C++ concurrency (Lu et al. ASPLOS 2008, 105 bugs): ~97% of non-deadlock bugs are atomicity or order
  violations; most show with 2 threads [memory; not confirmed this session].

### Detectors on real bugs (measured)
- Static checkers Error Prone + Infer + SpotBugs on Defects4J: found ~4.5% of 594 real bugs
  [summary, cited by later papers]. (27 of 594 = my memory.)
- Types: Flow or TypeScript would have caught ~15% of 400 public JS bugs (95% CI 11.5-18.5%) [checked].
- API-misuse detectors (4 tools, MUBench): best precision 11.4% (Tikanga); recall upper bounds 20-48%
  [checked].
- Generated unit tests (EvoSuite, Randoop, Agitar) on 357 Defects4J bugs: 55.7% found by some run,
  only 19.9% of single test suites found the bug; 16.2% of bugs were never even run [checked].
- Learned detectors: see section 2 (fake-only <10% precision; with real fine-tune 52-74%).

## 4. Sequence / state bugs (owner's extra question)

The owner is right that many real bugs are "things in the wrong order / missing step while it seems
to work". Measured evidence:
- MUBench: missing state check + missing call = the biggest API-misuse groups (see above).
- Node.js: 2/3 of 57 concurrency bugs are atomicity violations [checked].

Detectors and their numbers:
- Stateful property testing (QuickCheck state machines): Volvo/AUTOSAR, 3,000+ pages of spec turned into
  models, found >200 issues [checked]. (LevelDB bug that needed a 17-step sequence, Dropbox sync bugs:
  well-known talks by Hughes [memory].) No "percent of real bugs found" number exists for this.
- fast-check (JS/TS) has model-based testing (commands with check/run, asyncModelRun) [checked]. It
  lists bugs it found in famous npm packages (e.g., Jest toStrictEqual 0 vs 5e-324, js-yaml) [summary],
  but not which were found by model-based mode.
- Model checking design (TLA+ at AWS): DynamoDB spec, 939 lines, found 3 bugs, one needed a 35-step
  trace that passed reviews and tests [summary of the 2014 report]. Used on 10 big systems [summary].
  It checks the design, not the code.
- Event-race tools for Node.js: Node.fz (EuroSys 2017, fuzzes event order), NodeRacer (Endo & Moller,
  ~2020; finds event races "with higher probability than a state-of-the-art fuzzer") [checked]; exact
  counts not found.
- Generated call sequences + compare (Randoop/EvoSuite style = differential testing over call
  sequences): 55.7% of Defects4J bugs found across many runs (see above) [checked].
- Datasets of sequence/state bugs: small. NodeCB 57 (JS), MUBench 90 (Java), Java concurrency sets
  (JaConTeBe ~47) [memory], Go concurrency (GoBench ~100) [memory]. No large JS/TS set exists.

## 5. Recommendation (CPU-only, no GPU rental)

Top 2 data sources:
1. Fix commits from the libraries we actually migrate (and their npm deps), mined with `git log` +
   small-diff filter, each checked by running the repo's own tests (fail before, pass after).
   Same distribution as our target; CPU-only; zero download cost beyond git clones. Add the GitHub
   Advisory DB npm fix commits for security bugs.
2. SWE-PolyBench JS+TS (1,746 tasks) + Multi-SWE-bench JS/TS + BugsJS (453): runnable, test-checked
   real bugs, for honest TESTING of the bug-finder (keep them out of training). Docker images are big,
   so fetch only a few repos at a time (each image well under 1 GB is not guaranteed; check first).
   For extra training volume (no tests): TFix (~105k JS fix pairs, small download).

1 method:
- Two-phase training (He et al. 2022; RealiT 2022): pre-train on many bugs made by re-planting REAL fix
  patterns (SemSeed style: invert real fixes, plant in new places), then fine-tune on a few hundred
  real, test-checked fixes, with LOTS of correct code mixed in at the natural ratio. Measured jump on
  real bugs: precision from 1-10% to 52-74%.
- For the sequence/state bugs: use fast-check model-based testing (commands) on each migrated
  library: JS version = the model, Rust port = the real system (or the reverse). Every failure is a
  runnable, test-checked sequence bug, and these become new real training examples. This is a
  proposal, not tested by us.

## Sources
- BugsJS: https://bugsjs.github.io , https://people.ece.ubc.ca/amesbah/resources/papers/icst19.pdf
- SWE-PolyBench: https://arxiv.org/abs/2504.08703 , https://amazon-science.github.io/SWE-PolyBench
- Multi-SWE-bench: https://arxiv.org/abs/2504.02605 , https://neurips.cc/virtual/2025/poster/121692
- SWE-bench Multimodal: https://arxiv.org/abs/2410.03859
- SWE-smith: https://arxiv.org/abs/2504.21798 ; JS post: https://www.swebench.com/post-260113-swesmith-javascript.html
- BugPilot: https://arxiv.org/abs/2510.19898
- SWE-rebench: https://arxiv.org/abs/2505.20411 ; V2: https://arxiv.org/abs/2602.23866
- TFix: https://proceedings.mlr.press/v139/berabi21a.html , https://github.com/eth-sri/TFix
- Hoppity: https://iclr.cc/virtual/2020/poster/1851
- SemSeed: https://ml4code.github.io/publications/patra2021semantic
- BugLab: https://arxiv.org/abs/2105.12787 (read via ar5iv)
- He et al. distribution shift: https://arxiv.org/abs/2204.10049 (read via ar5iv)
- RealiT: https://arxiv.org/abs/2207.00301
- DeepBugs: https://arxiv.org/abs/1805.11683
- TSSB-3M: https://arxiv.org/abs/2201.12046 , https://zenodo.org/record/5845439
- PySStuBs: https://zenodo.org/records/4470130
- ManySStuBs4J: https://arxiv.org/abs/1905.13334 , https://zenodo.org/record/3653444
- MegaDiff: https://arxiv.org/abs/2108.04631
- CVEfixes: https://zenodo.org/records/13118970 ; MoreFixes: https://zenodo.org/records/20702039
- SecBench.js: https://github.com/cristianstaicu/SecBench.js
- GitHub Advisory DB counts: https://socket.dev/glossary/github-advisory-database ,
  https://github.blog/security/supply-chain-security/a-year-of-open-source-vulnerability-trends-cves-advisories-and-malware/
- CommitPack: https://huggingface.co/datasets/bigcode/commitpack
- Static detectors study: https://github.com/sola-da/StaticBugCheckers (Habib & Pradel ASE 2018)
- To type or not to type: https://blog.acolyer.org/2017/09/19/to-type-or-not-to-type-quantifying-detectable-bugs-in-javascript
- API misuse: https://arxiv.org/abs/1712.00242 (read via ar5iv)
- Generated tests vs real faults: https://homes.cs.washington.edu/~rjust/publ/unit_test_generation_effectiveness_ase_2015.pdf
- Node.js concurrency (NodeCB): https://gaoyu-cn.github.io/paper/2017-ase-nodecb.pdf
- NodeRacer: http://cs.au.dk/~amoeller/papers/noderacer/ ; Node.fz: https://www3.cs.stonybrook.edu/~dongyoon/papers/EUROSYS-17-NodeFz.pdf
- QuickCheck AUTOSAR: https://research.chalmers.se/en/publication/219899
- fast-check model-based: https://fast-check.dev/docs/advanced/model-based-testing/
- AWS TLA+: https://lamport.azurewebsites.net/tla/amazon-excerpt.html , https://cacm.acm.org/magazines/2015/4/184701-how-amazon-web-services-uses-formal-methods/fulltext
- Lu et al. 2008: https://www.cs.columbia.edu/~junfeng/10fa-e6998/papers/concurrency-bugs.pdf
