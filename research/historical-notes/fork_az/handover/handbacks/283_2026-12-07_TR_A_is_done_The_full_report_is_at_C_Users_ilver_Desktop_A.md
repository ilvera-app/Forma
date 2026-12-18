time: 2026-12-07T18:50:19.057Z
source: agent-a8a298b370e9b9504.jsonl
(helper output, saved verbatim; not owner text)

TR-A is done. The full report is at C:\Users\ilver\Desktop\AI\fork_az\guided\tr\a\REPORT.md. Nothing was tested; every mechanism is a proposal.

SOURCES
- Opened and read, short summaries only:
  - Schmidhuber's creativity page: https://people.idsia.ch/~juergen/creativity.html
  - Wikipedia: Chunking, Deliberate practice, Tacit knowledge, Cooperative principle (Grice), Computational creativity.
- Skimmed, because the page gave almost nothing: the Wikipedia pages on Boden and Hume, and the Thurston abstract (arxiv math/9404236). The Wundt page returned 404.
- From memory, not checked: Boden's three kinds, Maher/Grace, Csikszentmihalyi, Kaufman, Hofstadter, Alexander, Hardy, Poincare, Bratman, KAOS, Knuth, MDL. I did not use Dijkstra/Hoare quotes, since I could not cite them.

MAIN POINTS
- **Creativity:** Schmidhuber says "interesting" means how much the number of bits needed to store the data drops as you learn. Random data and already-known data are both boring. The exact version for us is the drop in library size, plus novelty (distance to the nearest of the 3,343 stored behaviour fingerprints) and value (passes the intent cube).
- **Sense:** experts keep thousands of chunks (read: Chase-Simon). Tacit knowledge is passed by watching and copying, not by rules (read). The free signal is the "twins": programs with the same behaviour that differ in steps, size or crash classes. These give exact better/worse labels with no human.
- **Warning on deliberate practice:** a critique I read says it explains only about 1% of performance in professions, so I would not lean on it.
- **Elegance:** MDL gives a price for both simplicity and generality. It must only break ties between programs that behave the same after a strong breaker, because "shorter wins" rewards the bug (53%).
- **Intent:** Grice's "said vs meant" maps to our max-disagreement question asker. Each breaker counterexample is a free "not that" row.
- **What we already have:** fingerprints, the gate, library learning, twins, the question asker, negotiation, the breaker and the efficiency profiler.

RANKED MECHANISMS (each has its cheapest test and drop rule in the report)
1. **Twin scorer.** A fast scorer trained on exact twin comparisons. Test it on held-out function families, against shuffled labels and a "fewer lines" rule. Drop it if it is no better than "fewer lines".
2. **Compression-progress curriculum.** Pick the next work by the biggest drop in library size. Test it on held-out rebuild at equal budget, against random picks and "most novel" picks. Drop it if it equals random.
3. **Edge-of-learnability picker.** Pick targets the machine solves about half the time. Test it against easy-first and hard-first. Drop it if there is no gain per hour.
4. **Own taste from owner rulings.** Each A-over-B ruling updates the axis weights. Test whether it predicts the next ruling above 50% after 10 rulings, against equal weights. Drop it if it does not beat equal weights.
5. **MDL library with a price.** Accept a helper only if the total length of all solved tasks falls. Test it against a count-based or random library. Drop it if it is no better than the random library.
6. **Canon plus counterexample loop.** Keep the best programs per cube, and store each counterexample as a "not that" row. Test rows needed to pin a target against fixed rows, only on targets with a close piece. Drop it if it equals fixed rows.

HONEST LIMIT
Our biggest finding is that coverage of real code is the wall, at +2.7 points per doubling. Mechanisms 2, 3 and 5 only matter if they beat that. Earlier results (T1, E3, C, A) give a real chance that 1, 2 and 4 will not beat their controls.

VERDICT
The theory says the free signals are exact: compression drop, twin differences and counterexamples. None is proven for real code.

NEXT 3 IDEAS
1. Test mechanism 1 (twin scorer).
2. Test mechanism 2 (compression-progress curriculum).
3. Test mechanism 4 on 10 owner rulings.

DROP THIS LINE IF
Mechanisms 1, 2 and 4 all equal their controls.
