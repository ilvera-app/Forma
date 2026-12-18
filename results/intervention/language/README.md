# Can describing verified goals teach Forma to understand English?

A speaker needs some grounding. If two words exchange meanings everywhere in a private language, a speaker and reader can agree perfectly while people interpret both words differently. Human question and operation pairs provide the initial link. Execution checks the operation. Human-written questions test whether the link transfers.

## Test design

The source is [WikiSQL](https://github.com/salesforce/WikiSQL). This is a local normalized program test with a restricted interpreter. These scores should only be compared within this experiment. Each intent consists of a selected column, an aggregation and a set of comparisons against values. Exact agreement requires matching all of those after normalizing numbers, wording of literals and filter order. A different program can agree on one table. Some structurally different programs are equivalent.

Of 56,355 training examples, 50,930 executed with usable rows under this interpreter. A hash of table ID split these into three populations.

- 25,771 human pairs supplied the speaker. It learned 573 recurring patterns by aligning column names and values, with 19,286 alignable examples. A pattern needs two occurrences, which can be on the same table. This is limited template induction.
- 15,146 separate pairs trained a verifier. It estimates the selected column, aggregation, bound values, columns and comparison operators from the question and table. It also provides the direct human baseline.
- 10,013 intent examples supplied only their programs and tables to the speaker. It proposed 38,657 descriptions. The verifier recovered the intended program 33,433 times across 9,104 examples. Another 595 produced matching answers with mismatched programs and were excluded. The verifier can share systematic errors with the reader.

Each single-source reader used 15,146 training rows. The mixed reader received twice that. All readers used the same design with supplied table matching, lexical features, boosted trees and n-gram logistic models. The generated readers also indirectly benefit from the human data used upstream. There was no pretrained language model. The reader receives only the question and table. Prediction files were locked before aggregate grading. This is procedural separation within a local experiment. An external blind evaluation remains open.

## Human English on 5,069 test table IDs

| Reader | Entire program out of 15,878 | Multiple filters | Strict subset |
|---|---:|---:|---:|
| Human pairs | 10,973 (69.11%) | 61.49% | 66.44% |
| Generated | 8,018 (50.50%) | 33.63% | 44.90% |
| Generated and verified | 9,004 (56.71%) | 47.45% | 50.96% |
| Human and verified | 10,895 (68.62%) | 60.65% | 65.66% |
| Shuffled generated sentences | 2 (0.01%) | 0% | 0.01% |

Multiple filters cover 4,915 questions. The strict subset covers 11,011 executable cases without an exact retained pattern or tokenized question already in training. Failure to align a pattern also qualifies, so this is only an approximate test of unfamiliar wording. Paired 95% bootstrap intervals resampling tables give a verification benefit of 5.55 to 6.86 percentage points. Adding verified examples to the human reader cost 0.21 to 0.79 points. This measures uncertainty across tables for this run, excluding retraining variance.

## Same meaning, different writer

On 13,773 intents with three available generated descriptions, the verified reader recovered 36,370 of 41,319 generated descriptions and 8,437 of 13,773 human questions. On 10,720 it understood all three generated versions. On **3,249 of those** it still missed the human version. The human-trained reader had 1,810 such failures. Even excellent consistency with its own speaker can hide a narrow vocabulary.

## Audit and second trial

Train and test IDs were disjoint. A subsequent [content audit](table-audit.json) found 14 test tables with identical headers and rows in training under different IDs. Removing them leaves 15,817 questions. Human accuracy is 69.11%, verified generation 56.66% and mixed training 68.62%. The conclusion survives this check.

In the [second trial](imagine/scores.json) the system sampled operation shapes from the human seed, then constructed goals using only rows and columns from a pool of 3,671 training tables. It had no need for the matching question or reference program on those tables. It used the supplied vocabulary of operations and grammar. It created 47,456 executable candidates with descriptions, of which 39,968 passed the verifier. These were sampled independently of the original labels and may coincide with existing goals.

On 8,421 separate development questions, training on 15,146 of these alone achieved 4,897 (58.15%). Training on human seed pairs scored 5,793 (68.79%). Adding 15,146 generated pairs scored 5,743 (68.20%). Adding the same number of real pairs from the speaker's data instead scored 5,825 (69.17%). The development split was used for this follow-up after the primary test. This is a separate exploratory check.

Use reverse generation to create test cases. Keep independently written descriptions as the quality gate. The weak point is learning which human expressions denote the same behavior and which small changes change the intended result. A promising next comparison would hold the operation fixed while varying how people express it, then hold wording nearly fixed while changing a single constraint. A fluent self-description cannot settle either question.

[Training plan](plan.json) · [Results](results.json) · [Paired cases](paired.json) · [Reader and speaker](../../../discovery/language.py) · [Primary protocol](../../../discovery/reversal.py) · [Goal construction](../../../discovery/imagine.py)

From Forma, use **python -B -m discovery.reversal grade**, **python -B -m discovery.paired** and **python -B -m discovery.imagine grade** to check the stored predictions against the local archive. Run with one BLAS and OpenMP thread for reproducible training.
