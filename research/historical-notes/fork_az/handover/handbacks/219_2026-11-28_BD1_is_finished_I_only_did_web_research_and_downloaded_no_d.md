time: 2026-11-28T20:37:06.275Z
source: agent-ab975a8a46c28ecd7.jsonl
(helper output, saved verbatim; not owner text)

BD1 is finished. I only did web research and downloaded no data. My notes are in C:\Users\ilver\Desktop\AI\bd1\notes.md. Every number there has a tag: [checked] means I read it at the source, [summary] means it came from a search summary that names its source, and [memory] means I did not check it this session.

**Short answer in plain words**
- There is no big JS/TS set of real bugs that you can run with tests. The ones you can run have a few thousand bugs at most.
- The big sets (100k to 3M bugs) are fix commits with no tests.
- Bugs we plant ourselves do not carry over to real bugs. This is a known, measured result, not just ours:
  - Detectors trained only on fake bugs scored about 90% on fake bugs but under 10% precision on real code (He, Beurer-Kellner, Vechev, ICML 2022).
  - BugLab: 19 of the 1,000 warnings it gave on real code were real bugs, about 2%.
- What fixes it: first train on fake bugs, then fine-tune on a few hundred real bugs, mixed with a lot of correct code.
  - In He et al., real-bug precision went from 3.4% to 64.8% (wrong variable), from 9.7% to 52.3% (wrong operator), and from 1.3% to 73.7% (swapped arguments).
  - Recall fell for some kinds. Swapped arguments went from 39.8% to 5.7%.

**Datasets**

| Dataset | Language | Size | Has tests? | Download | Link |
|---|---|---|---|---|---|
| SWE-PolyBench | 1,017 JS, 729 TS (2,110 total) | 2,110 | yes (Docker) | many GB in total | huggingface.co/datasets/AmazonScience/SWE-PolyBench |
| Multi-SWE-bench | 7 to 8 languages incl. JS, TS | 1,632 to 2,132 (no per-language split found) | yes, checked by hand | many GB | huggingface.co/datasets/ByteDance-Seed/Multi-SWE-bench |
| Multi-SWE-RL | 7 languages | 4,723 | runs, not checked by hand | large | same project |
| BugsJS | JS | 453 | yes | small | bugsjs.github.io |
| SWE-gen-JS | JS/TS | 1,000 (from real pull requests) | yes | ? | swebench.com |
| SWE-bench Multimodal | JS (visual) | 617 | yes | large | swebench.com/multimodal |
| SecBench.js | JS (npm security) | 600 | yes, each is a Jest test | small | github.com/cristianstaicu/SecBench.js |
| TFix | JS | about 105k fix pairs | no (ESLint only) | small | github.com/eth-sri/TFix |
| Hoppity data | JS | 290,715 commits | no | moderate | github.com/AI-nstein/hoppity |
| GitHub Advisory DB (npm) | JS | about 7,840 npm advisories | no, many link the fix commit | small | github.com/github/advisory-database |
| CommitPack | 350 languages | 4 TB; JS part about 5.4M commits, about 263 GB | no | JS part is over 1 GB, would need partial download | huggingface.co/datasets/bigcode/commitpack |
| TSSB-3M | Python | over 3M (about 1M cleaned) | no | 266 MB to 5.5 GB | zenodo.org/record/5845439 |
| PySStuBs | Python | 73,013 | no | small | zenodo.org/records/4470130 |
| ManySStuBs4J | Java | 153,652 | no | small | zenodo.org/record/3653444 |
| MegaDiff | Java | 663,029 diffs | no | a few GB | github.com/ASSERT-KTH/megadiff |
| Defects4J / GitBug-Java / BugsInPy | Java / Java / Python | 835 / 199 / 493 (from memory) | yes | about 1 GB or more | |
| CVEfixes | many | 5,365 CVEs in v1; v1.0.8 covers up to July 2024 | no | about 50 GB full | zenodo.org/records/13118970 |

Licenses are mostly not confirmed. Check each repo's LICENSE file before use (notes.md shows the few I found).

**How real bugs hide (measured)**
- **Real Python bugs (PyPIBugs):** wrong variable 53.8%, wrong comparison 17.1%, swapped arguments 11.9%. This set only holds the kinds the tool looks for.
- **API misuse (MUBench, Java):** a missing check is the biggest group (48 misuses: 25 missing null checks, 21 missing state checks). Next is a missing call (30).
- **Node.js order bugs:** two thirds of 57 real concurrency bugs are a check and an action split across async steps.

**Detectors on real bugs (measured)**
- Error Prone, Infer and SpotBugs together find about 4.5% of Defects4J bugs.
- Flow or TypeScript would have caught about 15% of 400 public JS bugs.
- The best API-misuse detector has 11.4% precision.
- Generated tests (EvoSuite, Randoop, Agitar) find 55.7% of 357 Defects4J bugs over many runs. A single run finds the bug only 19.9% of the time.

**Order and state bugs (the owner's extra question)**
- QuickCheck state-machine testing at Volvo/AUTOSAR found over 200 issues.
- TLA+ at AWS found 3 bugs in the DynamoDB design. One needed a 35-step trace that had passed reviews and tests. This checks the design, not the code.
- fast-check (for JS/TS) has a model-based mode built in. It has found bugs in famous npm packages, but its list does not say which mode found them.
- Node.js event-race tools (Node.fz, NodeRacer) exist, but I found no hard counts for them.
- No source gives a "percent of real bugs found" number for these tools.
- Order/state bug sets are all small: 57 for Node.js, 90 in MUBench.

**Recommendation (CPU only)**

Data source 1: real fix commits from the libraries we actually migrate and their npm packages. Keep each one only if the repo's own tests fail before the fix and pass after. These bugs look like our code, it runs on CPU, and git clones are cheap. Add npm fix commits from the GitHub Advisory DB.

Data source 2: SWE-PolyBench JS+TS (1,746) together with BugsJS (453), used only as a test set to measure the bug-finder honestly. TFix (about 105k JS pairs) can add training volume. The Docker images are big, so fetch one repo at a time and check sizes first.

Method: the two-step training above. First train on bugs made by re-planting real fixes in new places (SemSeed style: undo a real fix somewhere else). Then fine-tune on a few hundred real bugs from source 1, with a lot of correct code mixed in. For order/state bugs, run fast-check model-based tests with the JS library as the model and our Rust port as the real system; each failure becomes a new real bug we can run. This last part is a proposal we have not tested.

Not confirmed:
- SemSeed's exact numbers (I could not get the full paper).
- Licenses for most sets.
- Per-language counts for Multi-SWE-bench.
- Some figures from memory: Lu et al. 97%, the "27 of 594" count, and the Defects4J, GitBug-Java and BugsInPy sizes.
