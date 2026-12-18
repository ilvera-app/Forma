# How to read these intent experiments

The user wants Forma to work internally with the goals of a request, including unfamiliar combinations. The language input and the internal decision representation have different jobs.

## Representation

A candidate is an edge from a project item to an action, with a requested or prohibited polarity. Each record links to the original turn and token index. The archive stores five integers per edge and one 384-number half-precision vector. The number of rows depends on the request. The project item manifest, focus and available action examples are supplied. It is possible to express several actions on one object or the same action on several objects. A contradiction remains two proposals. Neither is permission. Timing, identity, motives, exception scope and long-running updates are outside this representation.

[Initial training](generate.py) creates 6,400 English turns. The six [action families](lexicon.txt) are testing, speed, design, editing, documentation and building. A renderer supplies annotations at a representative word along with its polarity and targets. Text presented to the model has no markup. The learner receives the annotations as training targets. The previous network learned from final states only. The comparison with that network changes both architecture and supervision.

## Language features

The public [all-MiniLM-L6-v2 model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) describes contrastive training on more than a billion sentence pairs. Here the encoder is frozen. It is an external source of language knowledge. Forma did not learn that knowledge from the small local dataset. [Downloaded file identifiers](encoder/hashes.txt) include the pinned revision and weight hash. Inference is local, with remote code disabled. No project inputs were sent for inference.

The [feature extractor](features.py) combines layers four and six and averages subword pieces per word. The [first network](relations.py) learns token-level requests, prohibitions and their targets. The same parameters are reused for every target. Relative distances to the supplied project names and the selected-item bit are explicit input features. A second step matches surviving words to contextual examples. The random comparison uses frozen random vectors for the same subword IDs. The pooled baseline uses target-weighted language averages without word-level supervision. It cannot emit new categories.

The [follow-up](transfer.py) gives the binding network the similarity to examples before it discards words. It also adds a token-identity view. A matched comparison learns from both views but never sees similarities. Another comparison removes the similarity signal only at evaluation. New actions come from [example cards](support.txt) and [additional cards](extra.txt) supplied to a shared matcher. Each contains eight phrases with marked words. The names are arbitrary identifiers. Relabeling them tests the plumbing, not understanding. This is a form of few-shot retrieval. No training on the four new actions took place. It cannot invent an action definition, and the matcher can pick the wrong nearest action.

## Evaluation boundaries

The old network is evaluated on compatible actions and empty initial state. Its extra receipt predictions count as errors. In the first trial the draft uses eight available action types, and the second trial adds two more. The relation models score complete sets of requested and prohibited item-action pairs. Duplicate identical edges count once. Missing a restriction and reversing one are reported separately. A reversal can coexist with a correct prohibition, which is why both numbers matter. Exact scores include distractors and multi-entity settings separately. The test prompts were written for these experiments and are not an independent sample of user behavior.

The [Git diagnostic](score.py) is a separate linear classifier on the frozen encoder. It uses the original 56 training examples and 80 exposed Git questions. A score improvement here cannot be credited to relation binding. The [outside control](outside.py) uses the official [CLINC150 repository](https://github.com/clinc/oos-eval) and the [benchmark paper](https://aclanthology.org/D19-1131/). It measures independent single-intent language retrieval and an artificial pairing diagnostic. It cannot establish software engineering performance.

## Reproduction

Run from this directory in Windows with Python, PyTorch CPU, Transformers, safetensors, NumPy, SciPy and scikit-learn. The existing encoder is local. Only fetch.py and outside.py access the network. The original weights can be redownloaded with fetch.py. Use features.py to reconstruct the disposable feature cache. Run relations.py then score.py for the initial experiment, transfer.py then transfer_score.py for the follow-up, and outside.py for the external control. These scripts replace derived files. The model weights, source hashes and evaluation results remain in this folder. CPU timings depend on other work. Run the inspection helper with a quoted question to examine local proposals. No helper executes an action.
