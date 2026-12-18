# What can a change reveal?

**First experiment · target missed.** [Protocol](protocol.md) · [SQLite results](results.txt) · [Raw traces](traces.json) · [Follow-up](follow.txt) · [Chapter plan](README.md)

## 1. The smallest observation we need

Proposed record O = (source, revision, run, intervention, channel, value). The first three fields locate the evidence. The intervention says what was deliberately changed, or marks a passive observation. Missing data stays distinct from a measured absence. In this experiment a run is a case and step, a change is an eight-bit mask and the sole channel reports whether a row returned. The fixture and seed reproduce the source. Real project version capture remains open.

The useful unit of reasoning is a **contrast** between observations where the other relevant conditions were held fixed. One matching value alone cannot identify its owner.

## 2. A relationship as a prediction

Imagine flipping an anonymous input A. A lookup stops matching. Flipping B alone also breaks it. Changing both restores it. That is evidence for a shared constraint. It cannot tell us which side is the request, whether either field means account, or whether two records represent one real person.

We supplied a model family. A partition P groups slots that must agree. For mask x, predict a match exactly when every group is constant within x. Begin with all 4,140 partitions of eight slots. After observation (x,y), retain H' = {P in H | P(x) = y}. Choose the next x minimizing the absolute difference between the two predicted group counts. A singleton is a candidate under these assumptions. Multiple survivors mean unresolved. An empty set refutes the family given reliable observations. If every slot changes together all 4,140 survive indefinitely.

The learner receives eight independently settable bits and a presence signal. Humans supplied deterministic resets, the equality family, the comparison strategy and the observation boundary. SQL, names, side assignments, pair counts and correct links are withheld from the search. This is a controlled interface in one Python process. No learned parser or invented representation is involved.

## 3. What interaction bought us

[Observer](observer.py) and [fixture](test_search.py). The development set exhausts 209 partial one-to-one mappings between four request and four storage slots, with shuffled controls. Counts are exact recoveries by query budget.

| Search | 8 | 12 | 16 |
|---|---:|---:|---:|
| Split remaining explanations | 32 | 135 | 195 |
| Singles then pairs, fixed order | 17 | 28 | 68 |
| Shuffled questions | 7 | 31 | 53 |

Fourteen remained unresolved. One still had 26 candidates. The 80,896 prediction checks across resolved runs include repeated cases and search inputs. All agreed with SQLite. The target of 209 by 16 failed. The Chapter 1 runtime executed a recovered model, rejected a gate based on it and replayed withdrawal after a changed lookup contradicted its forecast. The test harness triggers that withdrawal.

[Exploratory follow-up](follow.py). Across all 764 anonymous disjoint pair configurations, skipping questions with a known answer tied adaptive splitting at 704 by 16. Both needed 23 in the worst case. Splitting led 64 to 29 by eight. This comparison uses simulated responses. No general search advantage established.

## 4. Challenge the family itself

The SQLite rule accepting either of two matches answered yes to seven single changes. Only one candidate remained, predicting yes everywhere. Changing the first two inputs together returned no.

For every equality partition, two accepted masks a and b must yield an accepted a XOR b. Within each group both masks are constant, so their bitwise difference is constant too. This lets us demand a witness against the whole family without knowing the true rule.

In the follow-up, pairwise challenges exposed all 210 simulated ways of accepting either of two disjoint comparisons. They rejected none of the 4,140 equality partitions. Extra calls cost a median 6.5 and maximum 20 outside the family, median 1 and maximum 21 inside. This is additional work beyond the original budget. A rule rejecting only when three specific bits are all set escaped even after 21 extra checks. Silence is never proof.

## Decision

Keep observations, competing explanations and refutations separate. Carry the remaining uncertainty and the exact failing intervention forward. Keep inferred links in Chapter 1 as models without authority. Next capture one real project trace and identify which controls can actually be varied independently. Test whether a wrong account binding can be distinguished from a valid one when only those controls are available. Record indistinguishable alternatives and any human-supplied links. Reserve fresh cases for qualification.

Reproduce from this directory with Python 3.11+ using python test_search.py followed by python follow.py. The first script checks the protocol digest and writes traces.json. The two text files capture console output.
