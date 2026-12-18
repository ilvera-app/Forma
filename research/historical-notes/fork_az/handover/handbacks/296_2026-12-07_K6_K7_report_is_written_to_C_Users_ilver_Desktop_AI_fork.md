time: 2026-12-07T21:08:57.834Z
source: agent-a4c98e67e2a9f58ba.jsonl
(helper output, saved verbatim; not owner text)

K6 + K7 report is written to C:\Users\ilver\Desktop\AI\fork_az\guided\k67\REPORT.md. It is research and design only. I ran no tests, and nothing outside k67/ changed.

**Sources**
- I opened only the abstract pages for Darwin Goedel Machine, SICA, STOP and SWE-RL. One fetch (the Constitutional AI link, 2212.08073) was not relevant and I did not use it. The LILO/Stitch link (2411.04159) came back as an unrelated federated-learning paper and I did not use it.
- tr/b covered Darwin Goedel Machine and Absolute Zero in part.
- AlphaEvolve, Voyager, Reflexion, STP, expert iteration, RFT, test-time compute, EWC and the K7 theory are from memory and labelled unverified.
- I did not find the list of the 454 repos. Maybe it is bd3/repos; not checked.

**K6: what is real**
- **Definition:** "Getting better on its own" means a frozen held-out score rises each round with no human input, and never silently drops.
- **Ratchet:**
  - Three frozen sets: the 240 held-out real targets, a second set from repos not in the pool, and a regression set of every task ever solved.
  - Keep a round only if the first two don't fall and the regression set loses nothing. Otherwise roll back.
  - Split by repo and check for near-twins in memory.
  - Compare every round to a same-size control where plain random functions are added. We already know plain adding gives +2.7 points per doubling, so a gain with no control means nothing.
- **Real vs illusion:**
  - Real: exact checks, an archive of old versions, and new knowledge from outside.
  - Illusion: scores on tuned-on sets, self-judging, and "more rounds" that are really just more memory.
  - The Darwin Goedel Machine and SICA gains rely on big language models, which we don't have.
- **Ranking of the 8 mechanisms:**
  1. Knowledge ingestion flywheel.
  2. Verified-solution replay.
  3. Failure mining, used to steer which repos to fetch.
  4. Mutations of real code as curricula.
  5. Distillation into a fast guide.
  6. Decomposition libraries.
  7. Tool choice.
  8. Taste only from verified signals.
  
  Each has its CPU feasibility, free signal, likely failure, cheapest test, pass line and control in the report.
- **Best chance:** Design 1 is mechanisms 1+2+3 glued into a flywheel under the ratchet. The failure list steers where to fetch. It is the only lever that has ever moved a number. It will probably be slow and may plateau.
- **Long shot:** Design 2 learns taste only from verified fix pairs. It is one cheap script. The test is predicting which side of a bug-fix pair is the fix. It passes at 65% on held-out repos, above the "shorter" baseline. I put it at roughly 10-15%.
- **Not worth betting on:** Distillation, decomposition libraries and tool choice. Their learned versions already tied random in our earlier tests.
- **Drop lines:** The report gives a drop line for each mechanism. The whole K6 line is dropped if three ratchet rounds show no gain over the same-size control.

**K7: design thinking, three tests proposed**
Split by repo in all three.
1. **Co-change from structure:**
   - Predict which file pairs change together, using the later 30% of commits as the test set.
   - Pass: AUC at least 0.75, and at least +0.05 over "same directory" alone.
   - Controls: shuffled labels, and past co-change counts as the strong baseline.
2. **Module boundaries:**
   - Hide folder names and cluster files by import graph.
   - Pass: adjusted Rand index (ARI) at least 0.4 median, at least 0.2 above random graphs with the same degrees, and above "cluster by filename prefix".
3. **API stability:**
   - Predict whether an exported name's signature stays unchanged while its file keeps changing.
   - Pass: AUC at least 0.70.
   - Controls: shuffled labels, and importer count alone.

**Verdict:** The only proven way to keep improving is adding verified real knowledge under a ratchet, and learned helpers stay guilty until they beat a random control.

**Next ideas:**
1. Ratchet harness plus one flywheel round, 2,400 to 4,800 pieces from new repos, with a same-size control.
2. Verified-pair taste test.
3. K7-1 co-change test.
