time: 2026-12-07T17:46:17.013Z
source: agent-a115c66265208fc27.jsonl
(helper output, saved verbatim; not owner text)

# G1 REPORT: Guided Arena v1, research + design (2026-12-07)
All design here is a PROPOSAL. Nothing was run.

The Write tool refused to create REPORT.md (it said subagents must return findings as text). So the full report is below, as the brief allows. I did write C:\Users\ilver\Desktop\AI\fork_az\guided\g1\PASS_LINES.md (pass lines for X1-X3, written before any run). Please save this text as fork_az/guided/g1/REPORT.md.

## 0. How honest is the reading
- **Read this session (abstract page only):** SWE-agent 2405.15793, DAgger 1011.0686, Voyager 2305.16291. A fourth fetch, for execution-trace learning, returned GraphCodeBERT, the wrong paper. So the execution-trace claims are from memory.
- **Read properly earlier by R1** (fork_az/research/R1.md, which I reused and did not redo): AlphaEvolve, DreamCoder, Stitch, STaR, SWE-RL, POET, CrossBeam, Expert Iteration (skim), STP, AZR, "Survive or Collapse" (the GATE paper).
- **From memory, not re-checked:** Abbeel+Ng apprenticeship IRL, Ng+Russell, MaxEnt IRL, FlashFill/version spaces, Goldman+Kearns teaching dimension, Zhu machine teaching, Shafto pedagogy, CIRL, Christiano preferences, TAMER, Learning to Execute (Zaremba+Sutskever 2014), Scratchpads, AlphaCode, Self-Debugging, ReAct, CodeRL, Matiisen and Graves curricula, Sweller, Ericsson, Chi, Soloway, Bacchelli+Bird, Fowler, Beck.
- **Local facts used:** fork_az SUMMARY, PLAN, e6/REPORT, taste/t1/REPORT, night2/b/REPORT. Those say rebuild 31% vs find 27%, a perfect finder gets 32%, and real building is about 3%.

## 1. Short answer (plain)
1. A real developer is not mostly taught. They (a) read a lot of real code, (b) practise small tasks with fast exact feedback (run, test, trace), and (c) get a few high-value corrections: a review, a better version, a name, "this one is nicer".
2. So split the work in three.
   - KNOWLEDGE comes from reading more real code (free, CPU).
   - SKILLS come from self-practice with exact judges (CPU).
   - JUDGEMENT is intent, taste, what to prefer, what to ask. It is the only thing worth teacher time.
3. The hard number is that memory grows +2.7 points per doubling of 3,343 pieces. That is about 0.0008 points per added function, so 100 teaching moments used as "here is a function" give +0.08 points, which is nothing. A moment pays only if it generalises. The design measures that "leverage".
4. Most pieces repeat a known failure (section 8), so the prior is LOW on the b-240 rebuild. The part with a real chance is REPAIR (planted and real bugs) and intent-by-questions inside the pool. There a program already exists, so tools can act on it.
5. The weird idea (section 6):
   - INTENT is a finite set S of behaviours.
   - TASTE is a polytope P of weight vectors. Each A-vs-B ruling cuts it by one half-space.
   - The answer is the best program in S under the centre weight of P.
   - It is exact and predictable, and every teaching moment has a bit count.
   - Its limit is that taste is only as rich as the measured features. T1 says our features did not predict taste, so this is a test, not a promise.

## 2. Research

### 2.1 Learning from few teachers (idea, use here, catch)
- **DAgger** (abstract read): ask the expert on the states the learner visits.
  - Use: in exact worlds the expert is the JUDGE, so counterexamples are free. That is automatic DAgger. A human is needed only for taste and naming.
  - Catch: copying a teacher's trajectory is the drift of the sequential model (VISION 4b).
- **Expert iteration:** search is the expert and the net imitates it.
  - Use: search with tools is the expert, and a small guide learns from gated successes.
  - Catch: learned guide and library are about equal to random so far (E3, C).
- **Inverse RL / apprenticeship:** infer weights from a few demos.
  - Use: taste is weights over measured features.
  - Catch: T1 found features did not predict taste.
- **Programming by example/demo (FlashFill, version spaces):** a few examples pin a program in a tiny language.
  - Use: our intent is a SET of behaviours, and the question asker cuts it.
  - Catch: real npm text functions are outside any tiny language.
- **Preference learning (Christiano, TAMER):** A/B comparisons train a reward.
  - Use: the taste ruling protocol and active pair choice.
  - Catch: needs features that can express the teacher's taste.
- **Advice taking:** a human rule becomes a bias.
  - Use: a hint is a bias on enumeration order, in a closed vocabulary only.
  - Catch: words to spec added nothing (H).
- **Machine teaching (teaching dimension):** the smallest example set that identifies f is the true cost floor.
  - Use: it is exactly computable in the bool and list worlds.
  - Catch: only exact in small classes.
- **Pedagogical learner (Shafto, CIRL):** a learner that assumes a helpful teacher gets more bits from a hint.
  - Use: test it in the exact world.
  - Catch: unproven on real code.
- **Scaffolding and fading, worked examples:** tools and hints unlock per stage and are removed at the exit test. Demos are worked examples.
- **Curriculum with teacher (Matiisen, Graves, POET, Learning to Execute):** a progress bandit picks the task. Naive easy-to-hard can HURT, so sample a mix. The gate stops the "noisy-TV" problem.
- **Socratic/guided:** no machine evidence. It becomes the habit of calling the trace, diff and run tools, not a named method.

### 2.2 Tool-using code agents
- **SWE-agent** (abstract read): an agent-computer interface designed for the agent changed results a lot; 12.5% SWE-bench pass@1.
  - Catch: all of these systems (SWE-agent, ReAct, Self-Debugging, AlphaEvolve, Voyager) run on a big pretrained code model. We have none.
  - So v1 "tool use" is a small set of scripted workflows chosen by a bandit. That is a developer-shaped loop, not a learned one. Tell the owner plainly.
- **ReAct, Self-Debugging, Reflexion, CodeRL:** the equivalent for us is counterexample, then refine, which is CEGIS (R2).
- **AlphaCode:** sample many, filter by examples, cluster by behaviour. We already do this with fingerprints, so nothing is new.
- **AlphaEvolve:** exact evaluator plus an LLM mutator. We have the judge and lack the mutator.
- **Voyager** (abstract read): an executable skill library. The abstract does not isolate the library's share, and GPT-4 wrote the skills. We have the library (real pool functions) and lack the writer.
- **DreamCoder/Stitch:** library from repeated subterms in tiny DSLs. Our result: learned library about equals random library, except a few 8-bit cases.
- **Execution-trace learning** (memory): needs a neural sequence model. We can take the exact trace TOOL and a cheap "predict then run" self-test.

### 2.3 Human practice mapped to machine
- **Reading lots of code** (Soloway plans): ingest more real functions. This is the coverage wall, the dominant lever, and needs no teacher.
- **Code review:** a contrast pair (mine, better), then semantic diff, then a candidate rewrite rule verified on other functions.
- **Refactoring catalogue, simple-design rules:** rewrite rules with exact equivalence and a measured gain, only after a strong breaker (E6).
- **Deliberate practice:** gated tasks with solve rate in (0,1), plus a progress bandit.
- **Worked examples, self-explanation:** a stored demo with its trace. The trace diff of the failed try against the demo is the "self-explanation".
- **Spaced repetition, interleaving:** lessons are re-tested at rounds 1, 2, 4, 8, 16 and expire if they show no gain. Tasks are sampled as a mix.
- **Naming:** a concept dictionary. Its value is unproven (H), so it is the lowest priority.

### 2.4 Curriculum order
Values and operators, control flow, data structures, abstraction, tests, debugging, refactoring, API and intent. Read code before writing it. Tests and debugging come early because they are the feedback channel.

## 3. Design: Guided Arena v1

**Shape.**
- KNOWLEDGE comes from ingesting real functions.
- SKILLS come from gated self-practice with exact judges and tools.
- JUDGEMENT comes from budgeted teaching moments: hint, counterexample, better solution, A-vs-B, name.
- The learner is an enumerator, a small guide and scripted workflows chosen by a bandit. There is no LLM inside.
- The teacher (owner or Claude) is outside the loop and never sees held-out items.

### 3.1 Tool belt
A tick is 1 ms native or 1k interpreter steps. Every episode has a tick budget, and tools unlock per stage.

| # | Tool | Call | Returns | Cost |
|---|---|---|---|---|
| T1 | run | run(code, input) | output or exact error, steps | 1 tick/1k steps |
| T2 | batch_run | (code, inputs[]) | outputs + behaviour fingerprint | native for bool/u8 (13.6M evals/s) |
| T3 | judge | judge(code, task) | PASS, or FAIL + ONE smallest failing input from DEV probes, never held-out | 50 ticks; max 20 calls/task |
| T4 | trace | (code, input, max=200) | (node, value) list; first node differing from an optional expected value | 5 ticks/100 steps |
| T5 | diff | (A, B) | smallest differing input, changed AST nodes, plain words (L/D tool); says "cannot tell which is the fix" | 20 ticks |
| T6 | memory_search | (examples, fingerprint or concept name, k) | k runnable pool functions with fingerprint, size, group, agreement | 10 ticks |
| T7 | sense | sense(intent) | R2 test: ill-typed / contradictory / trivial / no short program / not load-bearing / OK | 5-200 ticks, cheap first |
| T8 | shrink | (code, failing input) | smaller failing input; delta-debug to the smallest failing sub-AST | 100 ticks |
| T9 | profile | (code, sizes[]) | steps per size, growth class | 20 ticks |
| T10 | scratch | put/get | per-episode notes, 4 KB; promoted only through the lesson gate | free |
| T11 | ask_world | (input) | the target's output on ONE input, picked by the max-disagreement asker | 1 question; max 10/task |
| T12 | ask_teacher | (move, context) | queues a teacher-inbox request; the machine does not wait | teacher units, capped per stage |

Left out on purpose: a type checker for npm code (no type info; well-typedness lives in T7), a breakpoint debugger (T4 covers it), and web search.

### 3.2 Curriculum ladder with exact exit tests
- **Worlds (all exist):**
  - W-bool6: exhaustive, 64 inputs.
  - W-u8: numeng, 256 unary and 65,536 binary inputs, exhaustive.
  - W-list: lists over {0,1,2} up to length 4, 121 inputs, exhaustive.
  - W-text: pool JS functions with about 1,400 recorded probes. This is NOT exact and is labelled "probe judge".
- **Data rules:**
  - Exit tests use tasks built by construction, or TRAIN packages.
  - The real held-out sets are never used for exit or tuning.
  - Bug pairs are split by package hash 50/50 into a practice half and an eval half, frozen before any run.
  - Exit tests allow tools, but no teacher and no scaffold hints.

| Stage | Skill | Tools added | Exit test | Control to beat |
|---|---|---|---|---|
| S0 Values | consts, ops on u8 | T1 T2 | 1,000 by-construction functions of size <=3 solved in 1e6 evals; equality on all 256 inputs | plain enumeration (plumbing) |
| S1 Control flow | select/if, min/max, bounded loop | T3 | >=90% of 500 held-out by-construction tasks (size 6-8) | enumeration, same budget |
| S2R Reading (optional) | predict output before running | T4 | 300 held-out pool functions, 20 outputs each, exact score | copy nearest fingerprint neighbour |
| S2 Data structures | map/filter/fold/take/sort/zip | T6 | >=80% of 300 held-out tasks (size <=9), exhaustive on 121 inputs | enumeration, random library |
| S3 Abstraction | reusable library | T10 | library cuts total size >=15% vs random-subtree library of equal size AND solves >=10% more held-out S2 tasks at equal budget | random-subtree library |
| S4 Tests | choose bug-exposing inputs | T8 | 300 held-out pool functions with machine mutants (equivalents removed): 8 chosen inputs kill >= random mix of strategies + 10 points | random mix (I: +20% over fixed order) |
| S5 Debugging | fix given 1 failing input | T4 T5 T9 | 300 held-out PLANTED bugs (<=2 edits): fix equals original on all probes (e6/pl breaker, 0 separations) for >=60%, AND evals-to-fix >=3x lower than blind 1-2-edit enumeration | blind edit enumeration |
| S6 Refactoring | same behaviour, better form | T7 | 200 pairs inside ONE fingerprint cluster: equivalent (zero tolerance for false accept) and reaches the smallest cluster member in >=50% | delete-subterm hill-climb |
| S7 Intent/API | sharpen vague spec by asking; implement 2 functions with a law | T11 | (a) in-pool targets: median <=3 questions (J: 1.86); (b) 50 stack/queue law sets pass the sq1 checker >=70% | fixed-row questions, enumeration |

A stage that fails its exit twice is NOT rescued with more teaching. It is logged as a diagnostic and later stages continue. The exception is S0-S2, which are plumbing. S2R, S3 and S6 are in because they are cheap to test, not because they are expected to pass.

### 3.3 Teaching-moment protocol
**Who and when.** The teacher is the owner (plain words, at most 1 minute, ONE question at a time, answers by click, pick or short name) or Claude (script). The machine asks via T12 only at STALLS: solve rate under 5% for 3 rounds on a stage. It never asks on a timer.

**Moves** (units are teacher cost; max is per stage / total):
- **HINT**
  - What: a pointer, not an answer. Closed forms only: a concept or operator id, a size bound, "split at output position k", "reuse piece id".
  - Cost: 1 unit. Max 3 per stage / 20 total.
  - Use: a prior weight on enumeration for similar fingerprints, stored as an advice rule with a context test.
- **COUNTEREXAMPLE**
  - What: an input where a candidate is wrong.
  - Cost: 0 if the judge supplies it, which is every exact world (automatic DAgger). 0.5 if the teacher must supply it. At most 10 teacher-supplied.
  - Use: it becomes a regression probe.
- **BETTER SOLUTION**
  - What: a program better, shorter or clearer than the machine's.
  - Cost: 3 units. Max 3 per stage / 15 total.
  - Use: it is added as a memory piece. The contrast pair also goes through T5 to make a candidate REWRITE RULE. The rule is applied to 20 other train functions and kept only if it is equivalent on all probes in every case and shrinks or de-duplicates at least 30% of them.
- **TASTE RULING**
  - What: A or B (both pass), plus a REASON from a closed list. The list is: shorter, fewer branches, no magic constant, reuses known concept, faster, no duplication, clearer name, other.
  - Cost: 1 unit (0.5 for A/B only). Max 15 per stage / 100 total.
  - Use: a half-space on the taste weights. The machine picks the pair that cuts the polytope most.
- **NAME**
  - What: a word for a cluster of runnable functions.
  - Cost: 1 unit. Max 2 per stage / 10 total.
  - Use: a dictionary entry with laws verified exactly. Lowest priority (H).

**Budget.** The v1 total is 100 teacher units, about 1.5 owner-hours in sessions of at most 10 moments.

**Storage.** One append-only `ledger.jsonl` holds id, stage, move, task fingerprint, payload, units, who, time and status. Derived stores are advice rules, memory pieces, rewrite rules, the taste polytope and the concept dictionary.

**Lesson gate.** A lesson is promoted only if it helps at least 2 other train tasks (or at least 5 of 20 similar functions) with no drop on the regression set. Otherwise it stays "local". Every promoted lesson carries its verified examples. Nothing is inferred silently.

**Reuse.**
- Replay: all promoted lessons are active every round.
- Regression: the S0..Sk exits re-run after each batch. A lesson that drops an earlier exit is quarantined.
- Spaced re-test at rounds 1, 2, 4, 8, 16, with expiry after 2 zero-gain tests.
- Leverage per lesson is items improved divided by units. If a move type has leverage under 1 after its first 20 units, stop using it.

**Leakage rules.**
- The teacher sees the train split only.
- The held-out 240, the eval-half pairs and the 40 bit tricks are never shown to the teacher.
- No demos are written "inspired by" those items.
- Every teacher output is logged with its source task id for audit.

### 3.4 Self-training loop between moments
1. **Task sources (all exact):** by construction; mutations of train pool functions; planted bugs (an inverse catalogue, endless supply); fingerprint clusters.
2. **GATE (E3):** deterministic, new fingerprint, non-trivial, not hard-codable, solve rate strictly in (0,1). Gate-off is the control each round.
3. **SCHEDULER:** a learning-progress bandit over (stage, difficulty), with a floor of 20% of tasks from earlier stages.
4. **PRACTICE:** scripted workflows picked by a bandit on task features.
   - W1 enumerate and judge.
   - W2 CEGIS: candidate, then T3 counterexample, then add a probe, then redo.
   - W3 memory-first: T6 neighbour, then edits.
   - W4 repair: T4 localise, then edits at the divergence node.
   - W5 compress (rewrite rules).
5. **GROW:**
   - A solved task becomes a candidate piece. It enters memory only if its fingerprint is new, it runs, and a held-out check passes.
   - Library compression runs once per round against a random library of equal size.
   - Knowledge by ingestion (the night4 extractor on more real packages) is the dominant lever. New third-party code follows the G2 sandbox rules, which I did not decide here.
6. **STALL check** feeds T12.
7. **LOG** per round: solves per stage, ticks per tool, gate pass rate, and a collapse check (fingerprint diversity of accepted tasks must not fall). A tool that is never used, or shows no gain, is deleted.

### 3.5 Intent and taste
- **INTENT** is a set S of allowed behaviours (table of allowed outputs, exact laws, combinators). It is sharpened by T11 and guarded by T7. It is finite, so bits are computable.
- **TASTE** has five parts.
  - (a) A feature vector phi, computed exactly from the interpreter. It holds size under the current library, depth, branches, constant bits, duplicate subterms, reuse gain, Kt steps and distinct names.
  - (b) A weight polytope P. A ruling "A over B" adds the half-space w.(phi(A)-phi(B))>0, with a soft margin that allows 15% flips.
  - (c) A witness list of the ruled pairs. A new pair is judged by the nearest ruled pair in phi-difference space. This is non-parametric and safer given T1.
  - (d) The REASON tag picks which features a ruling constrains.
  - (e) One P per concept group plus a global P. Groups with fewer than 5 rulings use the global one.
- **Active pair:** among equal-behaviour candidates, pick the pair whose half-space cuts P closest to half. This is the same idea as the max-disagreement asker (2.6 vs 19.4 random questions), applied to taste.
- **Decode** is the argmin over S of w_c.phi, with w_c the centre of P. It is deterministic and predictable.
- **Guards:**
  - Elegance counts only AFTER the strong breaker calls candidates equivalent (E6).
  - A new feature enters only if it is exactly computable AND raises held-out ruling agreement (X3).

## 4. Evaluation
**Real held-out sets (frozen, never trained on):**
- **E-B:** night2/b 240 targets, rebuild at k=20.
  - Baselines: plain finding 27%, memory build 31%, perfect-finder ceiling 32%.
  - Anything that only reuses memory is capped near 32%, and real building was about 3%.
- **E-BUG:** 1,012 pairs, eval half.
  - (1) Repair: parent plus one failing input must give a program equal to the true fix on the breaker's probes. The breaker separates 48.1% of pairs, so unseparable pairs are excluded and reported.
  - (2) "Which side is the fix".
  - Caution: fixes are longer in about 82% of pairs (R4). So "longer wins" is a free strong baseline, and it is the opposite of elegance. A taste model must beat "longer wins" and semantic diff.
- **E-TRICKS:** the 40 bit tricks (u32, sampled plus z3 where possible), with size compared to textbook. Baseline: T2 rediscovered 29 textbook ones by plain search.

**TEACHER BUDGET METRIC:**
- g = (score_after − score_before) / teacher_units, on the same items, paired, with a bootstrap interval.
- Leverage L = items improved per promoted lesson.
- It is always reported next to three equal-cost controls:
  - (c1) no teaching, same CPU;
  - (c2) random moves of the same type and cost (random hints, coin-flip rulings, random pool functions as "demos");
  - (c3) automatic best effort (k-medoid coverage choice, rule-based rulings such as "smaller").
- Teaching counts only if g beats both c2 and c3.

**Reference numbers:**
- The coverage law predicts n added functions give about 0.0008 x n points.
- One target is 0.42 points.
- A measured gain above the coverage-law level is generalisation. A gain at that level is noise.
- A win is net >= +6 targets (+2.5 points) on E-B, with a paired sign/McNemar test and 3 seeds.

**Exact-world version:**
- Intent bits = log2(|S before|/|S after|).
- Taste bits = log2(vol P before/vol P after).
- Both are compared to the teaching-dimension floor.

## 5. The 3 cheapest decisive experiments (pass lines are in PASS_LINES.md)
**Step 0 (a plumbing unit test, 1 day, NOT evidence).**
- In W-bool6, build the ledger, polytope, lesson gate and S0/S1.
- Use a synthetic teacher with hidden weights.
- Decode agreement must be at least 90% within 15 rulings or fewer, on 200 tasks.
- A fail means a code bug.
- A pass proves nothing about real code.

**X1: where could a teacher help at all? (about 0.5 day, analysis of existing results, early kill signal).**
- Inputs are night2/b res_strict.jsonl and the 1,012 pairs.
- (a) Classify the unsolved b-240 targets as: near piece exists but glue missing, no near piece, or not expressible.
- (b) Count the share of separable bug pairs whose fix is reached by 2 or fewer edits from a fixed mutation catalogue, checked by the breaker.
- PASS: at least 20% of unsolved targets are "glue or combinator missing, shared by 5 or more targets", OR at least 25% of separable pairs are repairable within 2 edits.
- Control: a shuffled pairing (a parent with another function's fix) must give about 0.
- DROP if both fail. Nothing is left for hints or tools to act on, and the ladder stops at S4 in the exact toys.

**X2: teaching leverage on real code (about 2 days, only if X1 passes).**
- Spend 50 units on demos (about 15) plus rewrite rules, from the train side.
- Compare against c1, c2 (15 random train pool functions) and c3 (k-medoid).
- Measure b-240 rebuild at k=20, paired, 3 seeds, plus L.
- PASS: net >= +6 targets over c2 AND >= +3 over c3. The coverage law predicts only about 0.01 points from 15 functions, so a pass would be real generalisation.
- DROP "teaching as knowledge injection" if the result is within ±3 targets of c2.
- Early stop after the first 5 demos if no other item improved.

**X3: is taste learnable at all? (about 1 day, 100 rulings, independent of X1).**
- Use 150 behaviour-identical, breaker-equal pairs from the pool, plus refactor outputs.
- The teacher (Claude first, owner for 30 of them) rules A/B with a reason.
- Three checks:
  - (i) test-retest: re-rule 40 pairs with the sides swapped;
  - (ii) 5-fold CV of the polytope/BT model against coin, best single feature ("shorter") and "reuses known concept";
  - (iii) transfer: predict "which side is the fix" on the eval half of bug pairs, against "longer wins" and semantic diff.
- PASS: test-retest >=85%, AND CV >=70% and >=+10 points over the best single feature, AND transfer >= "longer wins" +5 points. The last line is hard on purpose.
- DROP if test-retest is under 85%, or CV is within 5 points of the best single feature. That would be the T1 result again.

X3 can run beside X1, since the limit is 2 processes.

## 6. The weird idea, exactly (PROPOSAL)
"A lesson is a code word for a point in (intent set x taste polytope)."
- **Setup:** H is the set of programs in an exact world, for example 27,234 boolean functions of size <=8 (14.7 bits). Intent is the subset S of H consistent so far.
- **Teaching set:**
  - The teaching set of f (Goldman-Kearns) is the shortest example list that leaves f the only consistent member. Its length is the exact information cost.
  - A pedagogical learner (Shafto) assumes the examples were chosen to be informative. It can then infer f from fewer examples than the literal teaching set.
  - Test: in the exact world, count examples needed by a literal learner vs a pedagogical learner, using a max-information teacher script. It is cheap and exact.
- **Taste:**
  - Taste is a convex set P in weight space. Each ruling is one linear inequality.
  - A bisecting ruling halves the volume.
  - With d features, about d to 3d noiseless rulings pin the weights. Noise raises that.
- **Decode:**
  - Decode(S,P) is the argmin over S of w_c.phi. The same inputs always give the same answer.
  - Total teaching information is log2(|H|/|S|) + log2(vol ratio).
  - "No limit" holds only in the sense that more features and rulings keep cutting. The expressiveness limit is phi.
- **Where it fails:** where T1 failed, because features are blind to taste. X3 tests exactly that. The maths is sound but empty if phi is blind.

## 7. New vs already built
- **Already built:** exact judge, engine, sense test, gate, question asker, negotiation, semantic diff, breaker, pool, extractor, 240 targets, 1,012 pairs.
- **New in G1:**
  - one tool interface with costs and a stall-triggered teacher inbox;
  - a ledger with lesson gate, regression and expiry, so teacher cost is spent once;
  - a taste polytope with reasons and active pairs;
  - the teacher-budget metric with three equal-cost controls;
  - the repair stage S5, the one place tools act on an existing program.

## 8. Critical: where this repeats a known failure
1. **Coverage wall.**
   - Tools and teachers do not enlarge memory. The law is +2.7 per doubling.
   - Tools on b-240 are capped by "only 50 of 120 targets have a close piece" and the 32% finder ceiling.
   - Expect b-240 to barely move.
2. **Learned library about equals random library (E3, C).**
   - Voyager works because GPT-4 writes the skills. We have no writer.
   - Every library claim needs a random-library control.
3. **Toy wins did not transfer (R4).**
   - S0-S2 are such toys. They are plumbing, not evidence.
   - Real material enters at S4 and later, and in all evals.
4. **Taste not predicted by code features (T1); shorter-wins rewards the bug (E6).**
   - E6: the bug is picked in 53% with generic probes, and the breaker reached 48.1%, under its 50% line.
   - Taste v1 may simply fail X3. I rate fail more likely than pass.
5. **Words add nothing (H).** NAME is the weakest move, at 10 units.
6. **Adaptive questions about equal fixed rows on real targets (A).** T11 and S7 gains are expected only in-pool.
7. **Planter-finder learning equals the no-learning control (I).** Adversarial parts are NOT in v1.
8. **No language prior.**
   - The owner asked for a machine that "learns like a real developer".
   - v1 gives a developer-shaped LOOP with exact feedback, not a learner of the loop.
9. **Drift risk (VISION 4b).** Moves are corrections at stalls, not trajectories to imitate.
10. **Teacher leakage.** Claude knows the eval answers. The mitigation is train-split only plus an audit log. Owner-written moments carry more trust.
11. **Every number comes from a script that can be wrong.** Hand-check 20 examples per experiment, as in E6.
12. **The ladder and exit tests are my own constructions.** The order is plausible, not proven. Learning to Execute found naive curricula can hurt, hence the mixed sampling.

## 9. Verdict (one line)
Worth half a day of analysis (X1) and, if it passes, two cheap tests (X2, X3). It is sound as judgement-teaching, but on our evidence it will not break the coverage wall. Its likeliest real win is repair of planted and real bugs, not rebuilding functions.

## 10. Three best next ideas
1. **Make REPAIR the headline** (S5 plus E-BUG). Trace, diff and shrink act on an existing program, planted bugs give unlimited exact practice, and real pairs evaluate. It is the one place the tool belt can plausibly beat blind enumeration by a clear factor.
2. **Use teacher time mostly as a QUALITY FILTER on ingestion.** As the machine reads thousands of new real functions, the teacher rules A/B among behaviour twins. This joins coverage growth (the one proven lever) with taste (the owner's goal) at a small ruling count.
3. **Run the exact-world pedagogy study** (section 6): bits per moment, literal vs pedagogical learner, taste polytope. It is cheap and exact, and it gives the "mathematical" result the owner wants. Label it maths about teaching, not a result on real code.

## 11. What would make me drop this line
- X1 fails both parts.
- X2 shows teacher demos within ±3 targets of random demos.
- X3 shows test-retest under 85%, or CV within 5 points of "shorter".
- S5 shows tools do not cut evals-to-fix 3x vs blind edits on planted bugs (then the tool belt is decoration).
- Any gain vanishes under the random-library or random-moves control.

Files: C:\Users\ilver\Desktop\AI\fork_az\guided\g1\PASS_LINES.md (written). REPORT.md was NOT written (Write refused); the text above is the full report.
