# RELEVANCE: how other systems pick which saved parts to offer (research3)

Date: 2026-12-11. Web research only. No code was run. Numbers are taken from the papers or their reviews, as reported by the search tool.
Where I could not check a number in the paper itself, it says **[not checked]**.

## 0. Our gap, in one line
- lad2/lad3: the hand filter ("one fixed transform of the part's output gives the target on >= 90% of probes") reaches 14/18. The automatic size-3 grammar filter reaches 7/18.
- Offering too many parts bloats the pool. One relevant but heavy part (L_sort offered to max) can make a base task fail.
- So we need two things: **recall** (offer the needed part) and **cost control** (do not offer heavy or useless parts too early).

---

## 1. Premise selection in theorem provers (the biggest body of work)

The setup is the same as ours: a large library of proven facts, a new goal, and a search (the prover) that gets much slower when it sees too many facts.

### 1a. SInE (Hoder and Voronkov, 2011). No learning.
- **How:** start from the symbols in the goal. Add facts that contain a "rare" symbol of the goal. Repeat from the new facts' symbols, a few steps deep.
- **Data:** none. Pure rule.
- **Numbers:** won the large-theory division of the CASC prover contest (2008). Best settings differ a lot between libraries.
- **No LLM.**
- **For us:** this is like a symbol-overlap filter. It is cheap and a good fallback. It does not know about meaning, only shared names.

### 1b. MePo (Sledgehammer's old filter, Isabelle). No learning.
- **How:** iterative symbol overlap with the goal, like SInE, with weights for rare symbols.
- **No LLM.**
- **Numbers (2025, Lean port, LeanHammer paper):** recall@32 = 42.1%. Full-pipeline proof rate 26.3%.
- **For us:** a hand rule can be strong. In Lean 2025 MePo beat the learned random forest (22.3% recall@32).

### 1c. MaSh (Machine learning for Sledgehammer; Kühlwein, Blanchette, Kaliszyk, Urban 2013; JAR 2016).
- **Features:** the symbols and small sub-term shapes in the goal statement. Sparse (each goal has a few out of many thousand possible features).
- **Labels:** which facts were used in past proofs ("dependencies").
- **Learners:** a weighted sparse **naive Bayes**, and **k-nearest neighbours** (k-NN): find past goals with similar features, and offer the facts they used.
- **Data:** learns online, from every proof the user finishes. No separate training run. Works from a few hundred proofs up to whole libraries.
- **Numbers:** MaSh beats MePo on large libraries. The strongest filter is **MeSh = MePo and MaSh combined**. **[exact percentages not checked: the PDFs could not be opened]**
- **No LLM.** Runs on a laptop, in Isabelle by default for over 10 years.
- **For us:** the key idea is "a new task looks like an old task, so offer the parts the old task used". Plus: combine the learned list with the hand rule.

### 1d. HOL(y)Hammer and Flyspeck (Kaliszyk and Urban 2013-2015).
- **How:** naive Bayes and k-NN on symbol features, plus SInE as a second stage. Several selectors in parallel, each giving a short list to a prover.
- **Data:** Flyspeck, about 14,000 theorems.
- **Numbers:** about 39% to 47% of Flyspeck proved push-button (different setups).
- **Fixed list length:** they pass the top 128 facts. 128 was best for that prover. More was worse.
- **"Millions of lemmas" (JSC 2015):** they mined many extra lemmas from proof traces and added them to the library. With learned filtering, this **helped**, not hurt. **[exact gain not checked]**
- **No LLM.**
- **For us:** a bigger library is fine **if** the filter is good. Running a few different short lists in parallel (each with a time slice) is better than one long list.

### 1e. Alama et al. 2014, "kernel methods", MPTP2078 (Mizar).
- **How:** a kernel ranker (a smooth k-NN) on symbol features.
- **Numbers:** about 50% more problems than Vampire/SInE on this set.
- **Key evidence on size:** the same 2078 problems exist in two forms: "bushy" (only the facts the human proof used) and "chainy" (all earlier facts in the library). Provers solve **far more** in the small form. Perfect selection is worth a lot. DeepMath states the ceiling: about **56%** provable with perfect selection against about **40%** with the selection of that time (Mizar and Flyspeck).
- **ATPboost (2018):** gradient-boosted trees (XGBoost) with feedback from the prover (negative examples = facts offered but not used). About 15.7% better than k-NN (k-NN alone: 50.8%). In a loop of rounds it reached 86% on the hard set.
- **No LLM.**
- **For us:** "offered but not used" is a free negative label. We get it from every solved task.

### 1f. DeepMath (Alemi, Chollet, Irving, Szegedy, Urban, NeurIPS 2016). Small neural nets, no LLM.
- **How:** character-level and word-level networks (CNN, RNN) read the goal and a fact, and score the pair.
- **Data:** Mizar, about 32,000 theorems.
- **Numbers (from reviews, [not checked in paper]):** best net 62.95% against k-NN 59.34%, with up to 1024 facts. **k-NN was better when fewer than 128 facts were offered.**
- **For us:** with short lists (our case), simple k-NN is as good as or better than neural nets. Big nets need much data.

### 1g. HolStep (Kaliszyk, Chollet, Szegedy 2017).
- A dataset, not a tool: about 2 million examples of "is this step useful for this proof?" (HOL Light).
- Small neural nets reach about 83% to 85% accuracy on the yes/no question. **[not checked]**
- **For us:** shows the data size that neural selectors use. We have 18 tasks. That is far too few for a net trained only on real tasks.

### 1h. ENIGMA (Jakubův, Urban, and others, 2017-2023). Guides the prover's inner search, not the library choice.
- **Features:** hand-made clause features (symbol paths, counts), later hashed to a smaller size. Later versions use "anonymous" features (symbol names removed), so the model works on new symbols.
- **Learners:** first linear (logistic), then **gradient-boosted trees (XGBoost/LightGBM)**, later graph nets. Trees were the best for speed and strength.
- **Data:** proofs found by the prover itself, in rounds (prove, learn, prove again).
- **Numbers:** on 13,370 new Mizar theorems (MizAR 60, 2023), best method about 58% better than plain E. In Isabelle, +25.3% over best E in 15 s.
- **No LLM.**
- **For us:** (1) the self-training loop (solve, learn from what was used, solve again) works without any outside data. (2) "anonymous" features matter: new parts have new names, so features must describe **shape and behaviour**, not names.

### 1i. Tactician k-NN and Graph2Tac (Coq; Blaauwbroek et al. 2020-2024).
- **Tactician k-NN:** features of the proof state. Similarity = Jaccard overlap of feature sets. Fast lookup with MinHash and LSH forests. **Online: uses the 1000 most recent steps.** No training.
- **Graph2Tac (ICML 2024):** a graph neural net. Its special trick: it makes an embedding for a **new** definition from that definition's own graph, at once, without retraining.
- **Data:** about 120 Coq packages, 520,000 definitions. Graph2Tac trained for 20 days (a 2-day model was similar).
- **Numbers (2,000 test theorems, 10 min):** k-NN offline 15.0%, **k-NN online 25.8%**. Graph2Tac with new-definition task 26.1% (17.4% without it). **Both together 33.2%.** CoqHammer 17.4%.
- **k-NN is faster and leads at short time limits.** The net wins only with more time.
- **Online wins most when a theorem depends on 10 or more new definitions.**
- **No LLM** (k-NN has no neural part at all; Graph2Tac runs on CPU).
- **For us:** the simplest online k-NN, updated after every solve, matched a 20-day neural model. Recency (newest parts) is a strong signal. Two different selectors together beat either one.

### 1j. Lean random forest (Piotrowski, Fernández Mir, Ayers 2023).
- **Features:** names in the statement, plus "bigrams" (a head symbol paired with each argument). Names + bigrams were best. Longer shapes (trigrams) over-fitted.
- **Learner:** random forest, 300 trees, written in Lean, can learn online.
- **Data:** mathlib, about 20,000 to 40,000 training examples, 29,000 to 97,000 facts.
- **Numbers (Cover = share of needed facts in the top n):** forest 0.57, k-NN 0.52 (all facts). On the harder "source" split: 0.29 against 0.25.
- **Time per goal:** forest 0.28 s, k-NN 5.65 s (k-NN compares to every stored example).
- **No LLM.**
- **For us:** small shape features (size 2) beat bigger ones (size 3). This matches our grammar filter result: bigger patterns can miss.

### 1k. Recent neural selectors (2023-2025). Use small language-model encoders, so not our path, but the numbers tell us about data and list length.
- **Magnushammer (Isabelle, ICLR 2024):** embeds goal and facts, picks top 1,024, then re-ranks. Proof rate 59.5% against Sledgehammer 38.3%. BM25 (plain word overlap, no learning) 30.6%, TF-IDF 31.8%. Trained on 4.4 million pairs, but **0.1% of the data (about 44,000 pairs) already beat Sledgehammer**. A tiny 1-layer model (920,000 weights) got 40.7%.
- **LeanHammer selector (2025):** small encoder (23M-82M weights), 5.8 million pairs. Recall@32: 72.7% (MePo 42.1%, random forest 22.3%). Proof rate 30.1% (MePo 26.3%). It passes only **16 and 32** facts downstream. New user facts are embedded on demand, no retraining.
- **For us:** even the strong systems pass short lists (16-32). They try several list lengths (powers of two) with time slices.

### 1l. Exact index lookup in Lean (exact?, apply?). No learning.
- A "discrimination tree" stores each lemma by the shape of its conclusion. A goal finds lemmas whose conclusion can match its shape.
- It is exact and fast, but it misses lemmas whose conclusion is too general (a bare variable). Lean skips very broad patterns on purpose, to stay fast.
- **For us:** a behaviour index (store each part by what it does on probe inputs) is our version of this. Our hand filter is close to it.

---

## 2. Program synthesis

### 2a. DeepCoder (Balog et al., ICLR 2017). Small net, no LLM.
- **How:** a small net reads the input/output examples and predicts, for each library function, "does the target program use it?" (a yes/no score per function).
- **Data:** randomly generated programs from the same language. Unlimited, free.
- **Search use: "sort and add".** Search with only the top few functions. If that fails, add the next function and search again.
- **Numbers:** about 15x faster for depth-first search, more for sort-and-add. Roughly ten-fold speedups overall.
- **For us:** this is exactly our problem. Two ideas to copy: (1) train on **made-up tasks** built from the library itself; (2) the **sort-and-add** schedule. Our REVISIT pass is a rough version of it.

### 2b. DreamCoder recognition model (Ellis et al., PLDI 2021). Small net, no LLM.
- **How:** a net reads a task's examples and outputs weights for the library parts (in the released code, a "parent to child" table, so a part's weight depends on where it sits; **from memory, not checked in this session**). The search then lists programs from most to least likely.
- **Training:** 50% "replays" (tasks it solved) and 50% "fantasies" or dreams (programs sampled from the current library, run to make fake tasks).
- **Data:** only 100 to 200 real tasks per domain. The dreams supply the rest.
- **Numbers:** without the recognition model, LOGO and towers never solve more than 60% of held-out tasks. Full system: near 100%. Full system mean solve time 54 s (median 15 s).
- **Library size control:** the library is kept small by a "description length" score: a new part is kept only if it shortens the old solutions more than it costs to store.
- **Paper's own view:** library learning makes programs shorter (less depth) but adds choices (more breadth). The recognition model is what cuts the breadth back.
- **For us:** we have the same tension. Dreams are the answer to "we have only 18 tasks".

### 2c. TF-Coder (Shi, Bieber, Singh 2020-2022).
- **How:** a small model reads simple features of the input and output arrays (shapes, types, value overlaps) and lowers the cost of likely operations. A second model uses word overlap with a text description (naive Bayes or TF-IDF).
- **Data:** synthetic tasks made by its own search.
- **Numbers:** 1.78x average speed-up. 63 of 70 tasks.
- **For us:** it **re-weights** instead of filtering. Unlikely parts stay available, just more expensive. Nothing is lost by a wrong "no".

### 2d. Property signatures (Odena and Sutton, ICLR 2020), BUSTLE, CrossBeam.
- **Features:** a list of yes/no tests on input and output (for example "output is shorter than input", "output is in the input", "output is sorted"). Over all examples, each test gives all-true, all-false, or mixed.
- **Numbers:** a simple synthesizer with these features made twice as many correct programs in less than a tenth of the time. **[not checked]**
- **For us:** this is the natural feature set for our tasks. Our parts can also be described by the same tests, run on their outputs. Then "task looks like part" is a direct comparison.

### 2e. Probe (Barke, Peleg, Polikarpova, OOPSLA 2020). No net at all.
- **How:** search for a while. Take partial programs that solve some of the examples. Raise the weight of the parts they use. Restart the search.
- **Data:** none beforehand. It learns inside one task.
- **Numbers:** clearly faster than plain search and than a guided search trained on a corpus. **[exact numbers not checked]**
- **For us:** we already see near-misses (parts that explain most probes). These can raise a part's weight during the same task.

### 2f. LLM library learning: a warning.
- "Library Learning Doesn't" (NeurIPS 2024 workshop) and a 2025 follow-up: in LEGO-Prover and TroVE, saved lemmas were almost never reused. No lemma was reused twice. Turning off sharing changed nothing.
- **For us:** our reuse is real (L_sort in 4 laws in lad2). This is worth stating. And it shows why we must **measure reuse**, not assume it.

---

## 3. Case-based reasoning (CBR)
- **How:** retrieve old cases similar to the new problem, reuse their solution, revise, and keep the new case.
- **Similarity:** hand-chosen features with weights. Weights are often learned from which retrievals worked.
- **Known problem, "swamping" / the utility problem:** as the case base grows, matching costs rise, and the system can get **slower** than with no cases.
- **Fixes:** (1) a utility score per case: `usefulness = how often used x time saved - matching cost`; delete cases with negative usefulness. (2) "competence" maintenance (Smyth and others): keep a small set of cases that covers the same problems; drop the rest from the active set.
- **No LLM.**
- **For us:** this is our L_sort-for-max problem in another field. A part can be relevant and still not worth offering first.

## 4. The utility problem in learning to search (Minton, 1988-1990)
- Explanation-based learning saved "macro" rules, like our parts.
- With more saved rules, problem solving got **slower**. Each macro adds branches to the search.
- Faster hardware and better indexing did **not** fix it.
- Minton's fix: measure each rule's real usefulness while running, and keep only rules that pay for themselves.
- **For us:** our "LIB" arm (offer everything) losing even min is a textbook case of this.

---

## 5. What is known about library size and search speed
1. **Offering more facts hurts.** In provers, proof rate peaks at a short list and falls after (HOL(y)Hammer best at 128; DeepMath k-NN best near 64; LeanHammer passes 16-32). Same facts, smaller list, more proofs (bushy vs chainy).
2. **A bigger library is fine if the selector is good.** Kaliszyk and Urban added millions of mined lemmas and still gained, because the filter kept lists short.
3. **The selector itself must stay cheap.** k-NN slows linearly with library size (5.65 s per goal vs 0.28 s for a forest in Lean). Tactician fixes this with hashing (LSH) and a recent-items window. Lean fixes it with a shape index.
4. **Without filtering, learned parts slow search.** Minton (macros), CBR swamping, DreamCoder ("more depth, more breadth"), and our own LIB arm all show it.
5. **How systems avoid it:**
   - short lists, tried at several lengths with time slices (Sledgehammer, Magnushammer, HOL(y)Hammer);
   - sort-and-add (DeepCoder): grow the offered set only when the small set fails;
   - re-weight instead of filter (TF-Coder, DreamCoder): unlikely parts cost more, but stay reachable;
   - prune the library itself by usefulness (Minton, CBR utility, DreamCoder description length);
   - several different selectors in parallel or in union (MeSh, Graph2Tac + k-NN 33.2%).
6. **Data needs.** k-NN and naive Bayes work from the first few solved tasks, online. Trees need thousands of examples. Neural selectors need tens of thousands or more, unless trained on dreams (DeepCoder, DreamCoder).

---

## 6. General principles (5)
1. **"Similar task, same parts" is the strongest cheap rule.** k-NN and naive Bayes on simple features, updated after every solve, match much bigger models at short time limits (Tactician 25.8% vs Graph2Tac 26.1%; DeepMath k-NN best below 128 facts). No LLM needed.
2. **Describe tasks and parts by behaviour, not names.** New parts have new names. Features must be things like "output is sorted", "output is in the input", "output is one number" (property signatures, ENIGMA's anonymous features). Small features (size 2) beat bigger ones.
3. **Never make one hard yes/no choice. Rank, then grow the list.** Start with a few top parts, add more only when search fails (sort-and-add, list lengths 16/32/64...). A wrong rank then costs time, not the task.
4. **Rank by usefulness minus cost.** A relevant but heavy part should come later (Minton, CBR utility). This is exactly lad2's L_sort-for-max problem.
5. **Make your own training data, and combine selectors.** Dreams (tasks built from the library) fix "we have only 18 tasks". "Offered but not used" gives free negatives. Union of a hand rule and a learned rule (MeSh) beats either alone.

---

## 7. Small tests we could run later (all PROPOSAL, untested)

**PROPOSAL T1: dream-trained k-NN / naive Bayes selector.**
- Make 2,000 fake tasks by composing 1-3 library parts with base ops (as DreamCoder and DeepCoder do). Record which parts each one uses.
- Features: a fixed list of about 30 yes/no behaviour tests on probe input/output ("output sorted", "output length 1", "output value appears in input", "output <= max of input", ...).
- Train naive Bayes and k-NN: "is part P used?".
- Measure on the 18 ladder tasks: for each task, is every needed part in the top 3? Compare with the hand filter (14/18) and the grammar size-3 filter (7/18).
- Must keep the lad2 leak rule: no part may use a task's answers before that task is solved.

**PROPOSAL T2: sort-and-add with cost order.**
- Use any ranking (hand filter, or T1). Offer parts in rounds: 0 parts, then top 1, then top 2, then top 4, each round with a time slice.
- Inside a round, put cheap parts before heavy ones (cost = the part's own run time on probes).
- Run all 5 orders from lad3. Check: solved count, and "no base task slower than max(2x NOLIB, 5 s)". The key case: max after sort, in shuffles 1 and 2.

**PROPOSAL T3: library growth stress test.**
- Add 20, 100 and 400 "distractor" parts to the library: correct programs that no ladder task needs (for example random compositions from T1).
- For each selector (none, hand filter, T1, union of hand + T1), record solved count and total CPU time on the 18 tasks.
- This shows the curve that matters: does each selector stay flat as the library grows, or does it slow down like the LIB arm?
