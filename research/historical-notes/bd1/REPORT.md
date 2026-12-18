# BD1: real-bug data sources and methods (web research, no downloads)
Saved by main. Full notes with [checked]/[summary]/[memory] tags: bd1/notes.md.
- No big runnable JS/TS real-bug set exists. Runnable: SWE-PolyBench 1,746 JS+TS, Multi-SWE-bench, BugsJS 453, SecBench.js 600, SWE-gen-JS 1,000.
- Big sets have no tests: TFix ~105k JS, Hoppity 290k JS commits, CommitPack JS ~5.4M commits, TSSB-3M Python, MegaDiff Java.
- Planted bugs do not transfer (He et al. ICML 2022: <10% precision on real code; BugLab ~2%). Fix: pretrain on synthetic, fine-tune on a few hundred real bugs + much correct code (precision 3.4%->64.8% etc., recall can fall).
- Real bug kinds: wrong variable/comparison/args (Python), missing checks (Java API misuse), Node.js order bugs 2/3 are check+action split across async steps.
- Detectors on real bugs: static tools ~4.5% Defects4J; types ~15% of JS bugs; generated tests 55.7% over many runs.
- Order/state: QuickCheck state machines, TLA+ at AWS (design level), fast-check model-based for JS. No %-found numbers anywhere.
Recommendation: (1) mine verified fix commits from our own libs + npm advisories (BD2 pilot running); (2) SWE-PolyBench + BugsJS as honest test set, TFix for volume; method: SemSeed-style real-fix replanting, then fine-tune on real bugs; fast-check model-based JS-vs-Rust for sequence bugs (proposal).
