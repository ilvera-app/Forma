# Checkpoint 01 · A mathematical candidate for a thought

**Status.** This is an executable hypothesis for one small part of Forma. We are testing whether a revisable numerical summary and a stable evidence record can coexist. An observation in the test represents one function call. A thought about the function aggregates 16 observations. The same template could represent a claim about a person, a design or Forma's own limitations. That last step remains untested.

## 1. What one thought contains

Write a local state as

    Tᵢ = (key, branch, revision, scope, origin, reference, dependencies, encoder version, hᵢ)

The reference points back to an exact record, such as a trace or specification. Each dependency names a record and the revision used. Origin distinguishes observed events, imagined events and derived statements. Scope identifies the assumptions under which the claim applies. hᵢ is a replaceable vector of learned numbers. Two thoughts can have identical vectors and incompatible evidence. An exact identity can persist across changes of encoder.

The prototype's packed layout reserves 104 bytes. The identity and evidence reference use 8 bytes each. Scope, revision, branch, edge offset and encoder version use 4 each. Edge count uses 2. Origin and status use 1 each. Sixteen float32 values use 64. Eight 32-bit local dependency indexes with 32-bit revision tags add 64 bytes. One million such entries would therefore occupy 168 MB before evidence, indexes, branch history, model weights, buffers and allocation overhead. This is a layout estimate. The Python transaction prototype uses higher-level objects and does not achieve that density.

**A distinction to preserve.** A reference to a perfect copy of what an experiment reported does not establish that the experiment measured the right thing. Likewise, a vector can predict a claim with high confidence while its proof is missing.

## 2. How thoughts interact

For the specific learning experiment, xᵢ is a 16-bin byte histogram of one recorded output after removing its first serialisation character. It loses order and many distinctions. pᵢ is a learned position vector. Aᵢⱼ equals one when two different call positions produced identical encoded outputs, zero otherwise. We supplied this relation. It is not a learned connection.

    hᵢ⁰     = tanh(W₀ xᵢ + b₀ + pᵢ)
    mᵢᵗ     = Σⱼ Aᵢⱼ hⱼᵗ / 15
    hᵢᵗ⁺¹   = ½ hᵢᵗ + ½ tanh(W [hᵢᵗ, mᵢᵗ] + b)
    z       = meanᵢ hᵢᵀ
    forecast = sigmoid(V z + c)

The square brackets mean concatenation. All nodes read the previous round. We divide by the maximum possible number of neighbours, 15, so a message carries information about how many matches occurred. Averaging only over existing neighbours would hide that count. The old state and proposed change get equal weight. This does not guarantee convergence. We tested fixed depths, not indefinite iteration.

One version shares all 16 pooled coordinates across two question families. Another learns two independent eight-coordinate views. In both cases the readout predicts the same 256 binary facts. The training loss averages squared forecast error over functions and questions. A second family can improve or impair the first. Report both scores individually.

**Zoom and revision are different operations.** Zoom means recovering detail from evidence or obtaining another observation. More rounds of reasoning can reorganise available evidence. They cannot distinguish two situations identical in every visible input. A conflict with exact evidence therefore calls for revising a forecast or its assumptions. Repeating the same calculation longer cannot supply a missing fact.

## 3. What makes updates safe to combine?

A round reads snapshot S. A proposal names a key, expected revision, new value, origin and the exact records it read. In the prototype, duplicate writers, stale reads, stale writes and direct reads of sibling writes reject the batch. Otherwise changes appear together. A record becomes stale when a dependency is stale or no longer has the referenced revision. Repeat until no new stale records appear.

    stale₀ = records with changed or missing prerequisites
    staleₖ₊₁ = staleₖ ∪ {i where some dependency of i is in staleₖ}

With a finite set and only accumulating invalidations the operation stops. Snapshot arithmetic is order independent for a fixed order of summation inside each node. A real floating-point parallel reduction may still change low bits. Invalidation only follows declared dependencies. Undiscovered dependencies remain a serious problem.

The transaction demo uses separate snapshot dictionaries, trusts origin labels supplied by its caller and tests a small number of cases. It is not a trusted proof kernel or concurrent database. Stale records must never be treated as authorised actions. Unrelated records can survive. An imagined observation can suggest a real test, but it does not become an observed event by raising its score.

## 4. What was tested together?

The neural experiment uses numeric states and synchronous messages. The transaction experiment exercises exact records, branching and revision dependencies. The scale experiment times only the numerical update on synthetic sparse links. These pieces are not yet one end-to-end learner. A [follow-up integration test](revision-results.txt) restores a real observation, invalidates affected predictions and compares the result to rebuilding from scratch.

[Checkpoint results](README.md) · [Plan before scoring](plan.md) · [Neural experiment](learn.py) · [Engineering checks](mechanics.py)
