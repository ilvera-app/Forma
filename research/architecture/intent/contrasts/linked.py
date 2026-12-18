"""Exact finite identifiability examples. These are hypothetical rules, not user labels."""
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
NAMES = ("shared", "personal", "timed", "time_alone", "either")
CELLS = tuple(product((0, 1), repeat=2))


def allowed(person, time):
    return (1, person, person & time, time, person | time)


def rank(rows):
    pivots = {}
    for raw in rows:
        row = list(map(Fraction, raw))
        for i in sorted(pivots):
            row = [a - row[i] * b for a, b in zip(row, pivots[i], strict=True)]
        if any(row):
            j = next(i for i, a in enumerate(row) if a)
            pivots[j] = [a / row[j] for a in row]
    return len(pivots)


def from_git():
    # Saved comparisons with all fields available, no reconstructed text reader.
    git = json.loads((BASE / "goals/contrast.json").read_text(encoding="utf-8"))
    tags = json.loads((BASE / "assurance/ledger-results.json").read_text(encoding="utf-8"))
    results = []
    for case, tag in zip(git["scenarios"], tags["conditional"], strict=True):
        records = case["alternatives"]["timed"]["records"]
        masks = []
        for record in records.values():
            assert set(record.values()) <= {"equal", "different"}
            base = all(record[k] == "equal" for k in ("body", "file", "reference"))
            person, time = [int(record[k] == "equal") for k in ("person", "instant")]
            masks.append(allowed(person, time) if base else (0,) * len(NAMES))
        counts = tuple(map(sum, zip(*masks, strict=True)))
        for i, role in enumerate(NAMES[:3]):
            expected = ("no matching receipt", "single match", "duplicate")[counts[i]]
            assert case["alternatives"][role]["status"] == expected
            alt = tag["alternatives"][role]
            assert not alt["possible"] and len(alt["known"]) == counts[i]
        results.append(counts)
    assert len(results) == 7
    return results


def identify():
    # Nondecreasing Boolean functions accepting a perfect match.
    monotone = {table for table in product((0, 1), repeat=4) if table[-1] and all(
        table[i] <= table[j] for i, (x, y) in enumerate(CELLS)
        for j, (u, v) in enumerate(CELLS) if x <= u and y <= v)}
    single = [allowed(*cell) for cell in CELLS]
    assert set(zip(*single)) == monotone and len(monotone) == 5

    counts = from_git()
    unique = [tuple(int(k == 1) for k in row) for row in counts]
    a, b = allowed(1, 0), allowed(0, 1)
    pair = tuple(x ^ y for x, y in zip(a, b, strict=True))
    ranks = dict(original_three=rank([r[:3] for r in unique]), expanded=rank(unique),
                 all_singletons=rank(single), with_pair=rank(single + [pair]))
    assert list(ranks.values()) == [3, 3, 4, 5]
    # Compare observation distributions for *separately scored* windows under two
    # equal mixtures. Equality of marginal histograms need not imply joint equality.
    left, right = (1, 3), (2, 4)
    for probe in counts + single:
        assert sorted(probe[i] for i in left) == sorted(probe[i] for i in right)
    assert [pair[i] for i in left] == [1, 1] and [pair[i] for i in right] == [0, 0]
    panel = [tuple(rows) for rows in zip(*single[:3], strict=True)]
    assert len(set(panel)) == 5
    assert max(len(set(zip(*two))) for two in combinations(single, 2)) < 5
    return dict(order=NAMES, counts_by_window=counts, ranks=ranks, on_pair_unique=pair,
                answers_on_00_01_10=panel, mixtures=[[NAMES[i] for i in s] for s in (left, right)])


def bounds(denominator=16):
    # All four-cell histograms on a rational grid. Verify sharp extrema.
    observations = {}
    n = denominator
    for both in range(n + 1):
        for a_only in range(n - both + 1):
            for b_only in range(n - both - a_only + 1):
                key = (both + a_only, both + b_only)
                observations.setdefault(key, set()).add(a_only + b_only)
    for (p, q), possible in observations.items():
        assert min(possible) == abs(p - q)
        assert max(possible) == n - abs(n - p - q)
    return dict(denominator=n, marginal_pairs=len(observations),
                at_half_each=[min(observations[n//2, n//2]), max(observations[n//2, n//2])])


def parity():
    rows = list(product((0, 1), repeat=3))
    even, odd = [[x for x in rows if sum(x) % 2 == i] for i in (0, 1)]
    for size in (1, 2):
        for subset in combinations(range(3), size):
            def marginal(law):
                return Counter(tuple(x[i] for i in subset) for x in law)
            assert marginal(even) == marginal(odd)
    wins = [sum(sum(x) == 1 for x in law) for law in (even, odd)]
    assert wins == [0, 3]
    return dict(even=even, odd=odd, exactly_one_out_of_four=wins)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print(json.dumps(dict(receipts=identify(), bounds=bounds(), higher_order=parity()), indent=2))
