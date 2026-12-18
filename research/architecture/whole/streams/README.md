# A learned representation that runs, explains a missing byte and survives edits

14 December 2026 · [Protocol](protocol.md) · [Proof and assumptions](algebra.md) · [First forecasts](forecasts.json) · [Complete results](results.json) · [Incremental experiment](editing-results.md)

**Keep the mechanism. The unassisted learner missed the target.** A student receives one bit from each probe of a real decoder. It invents states that distinguish what may happen next. A numeric compiler turns those states into [C code](generated/stream_f3cc659cd1e497ce.c). Exactly the same states can recognize a stream, recover a shortest continuation, find a difference between two programs and update an index after an edit. No examples were labeled for those later tasks.

## One concrete failure and repair

For the single byte E0, the first UTF-8 program said the past was beyond repair. Yet the sequence E0 A0 80 succeeds. Over 232,434 binary observations had failed to reveal that distinction. The teacher supplied the separating **input**. The learner asked new questions and expanded its seven states to nine. The revised machine knows that the prefix can be completed using A0 80. In decimal these bytes are 160 and 128.

The checker explored 17,685 reachable states including terminal rejection, performing 4,527,104 actual nonterminal transitions. A checked map groups those states into nine that have the same possible futures for the single completion bit. The discrepancy was a missing distinction in the learner. Adding a name for an encoding or an instruction about that byte range was unnecessary. The native teacher has extensive privileged access, including the [public state API](https://docs.python.org/3.12/library/codecs.html#codecs.IncrementalDecoder.getstate). This is a practical option when a precise existing implementation is available.

## Initial held results

Development used ASCII, Shift JIS and UTF-16 little endian. They are outside the thirteen below. The student had no access to the nominal encodings, target states, decoded text, prior domain segmentation or reference examples. It used the whole byte alphabet and [a supplied finite-state learning procedure](latent.py). Every membership-only proposal was frozen before observing the held implementations' states. **All 3,160,980 acquired responses agreed with their resulting programs. That did not prevent the three exposed errors.**

| Official outcome | Interfaces |
|---|---|
| 8 exact from terminal observations | UTF-16 big endian, Latin-1, CP1252, CP932, CP950, Big5, GB2312, Johab |
| 3 errors repaired with a counterexample teacher | UTF-8, UTF-8 signature, EUC-JP |
| 2 unresolved at the original 300,000-state limit | GB18030, EUC-KR |
| Separate deliberate limit check | UTF-7 exceeded 4,096 states and stays unknown |

The [10/13 requirement including UTF-8](protocol.md) failed. Across eleven closed interfaces, [the checker](proof.py) validated 76,738,560 actual transition calls, 299,770 reachable states including sinks and 100 observable classes. Exact agreement is for arbitrary finite streams **conditional** on deterministic, complete and restorable state, and the specified single-byte incremental calls with strict errors. It covers the final completion bit. It says nothing about the decoded characters or which encoding the author intended. Two UTF-8 signature observations differed from one-shot decoding, including the EF prefix. A proof for one contract cannot be reused for the other.

| Method | Exact interfaces out of 13 | Correct shortest completion on 100 representative prefixes |
|---|---:|---:|
| Whole-word lookup through length two | 0 | 78 |
| Single-byte success | 2 | 23 |
| Best segmentation into accepted blocks of length one or two | 7 | 78 |
| Blind learned state | 8 | 98 |
| Collapse learned states by their current answer | 2 | 31 |
| Learned state after teacher review | 11 | 100 |

The collapsed view also proposed six invalid completions. A shortest completion is the empty string for a complete prefix, and is unavailable for an irreparable prefix. The 100 representative checks alone are incomplete evidence. For an exact program, the closure proof [compares every reachable pair](proof.py) and transfers equality to all possible continuations. For the other programs no such claim follows. Blind models also found the shortest difference in all 55 pairs with two closed references. The other 23 pairs had insufficient grading evidence. Short witnesses between programs are an easier task here than learning every exceptional case.

Learning the thirteen blind candidates took 32.81 s. Privileged native traversal alone took 192.43 s. On the eleven closed sources a student with a full equivalence teacher from the start used 227,122 terminal queries in total. The teacher changes the cost and information available. It cannot be counted as zero-cost self-training.

## Revisiting the two withheld cases

[Follow-up plan](limits.md). These are separate, post-failure checks. Both first programs were wrong.

- [GB18030](gb18030-review.json) closed at 329,090 raw states under the increased resource ceiling. The learner had ten states and needed eleven. The distinguishing stream was E3 32 9A 36. The original process, with a higher bound and one new teaching signal, produced an exact revision.
- [EUC-KR](euc_kr-review.json) has a deferred eight-byte path. The [CPython branch](https://github.com/python/cpython/blob/v3.12.10/Modules/cjkcodecs/_codecs_kr.c#L97-L151) and [buffering wrapper](https://github.com/python/cpython/blob/v3.12.10/Modules/cjkcodecs/multibytecodec.c) suggest a product of six independent sets after a two-byte marker. Under the assumption that this published code matches the installed behavior, a separate checker identified the marker and used one positive encoded sample. It tested all 11,172 accepting combinations, 983,040 two-position challenges and 70,000 extra streams. The learner recovered an 18-state program with the assisted reference. The completeness of the factorization is an extra source assumption. This receives no full native-closure credit.

## Verification level

[Independent challenges](checks.json) covered 72 small worlds, 575 learned states, 2,557 distinctions needed between state pairs, 575 deliberately damaged programs, 72 damaged reference maps and a rare exception requiring a 12-byte input. [Compiled transition checks](compiled.json) and [editing results](editing-results.md) test another implementation. Different machines in one standard library are not independent engineering projects. The state learning uses an established family of algorithms. It is not a neural claim. No whole-repository migration, open-ended language result or live editing permission follows.

To verify existing artifacts in this folder run python -B seal.py verify, python -B trial.py assess test, python -B compare.py and python -B compile_all.py. To rebuild start with the method files in a clean local copy. Prepare development with native.py dev, trial.py propose dev, trial.py assess dev and checks.py. Then use seal.py freeze, trial.py propose test, seal.py close, native.py test, trial.py assess test, compare.py and compile_all.py in that order. Preserve hashes and separate timing captures. The independent extensions are extra_states.py and extra_product.py. The latter checks source identity over the network. The original [source records](source-utf-8.json) are observations, not generated inputs to the learner.
