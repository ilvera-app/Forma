"""Post-hoc math diagnostic. No text inference, fitting, execution, or live judgments."""
import ast
import json
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ARCHIVE = BASE / "assurance"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def vocabulary():
    # Use the old manifest without importing the training pipeline.
    tree = ast.parse((ARCHIVE / "constraints.py").read_text(encoding="utf-8"))
    actions, = [ast.literal_eval(node.value) for node in tree.body
                if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == "ACTIONS"]
    return frozenset(str(i) + action for i in range(3) for action in actions)


def labels():
    for name in ("relations/trial.txt", "relations/transfer.txt", "relations/mask.txt",
                 "check/situations.json", "repair/challenge.txt", "repair/clauses2.txt",
                 "repair/link_cases.txt", "assurance/guards.txt", "assurance/limits.txt"):
        source = BASE / name
        if name.endswith(".json"):
            for i, (_, task, report, request, *_) in enumerate(read(source)):
                yield f"{name}#{i}.report", report, set()
                yield f"{name}#{i}.request", request, {"0" + task}
        else:
            for i, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
                edges, text = line.split("|")[-2:]
                yield f"{name}:{i}", text, set(edges.split())


def split(edges):
    return ({e for e in edges if "!" not in e},
            {e.replace("!", "") for e in edges if "!" in e})


def accepts(rule, plan):
    required, banned = rule
    return required <= plan and not banned.intersection(plan)


def contrasts(rule, universe, pooled):
    """Only the proposal and vocabulary are visible when selecting these probes."""
    required, banned = rule
    assert required.isdisjoint(banned) and required | banned <= universe
    free = universe - required - banned
    yield "base", required
    if pooled and free:
        yield "free together", required | free
    for bit in sorted((required | banned) if pooled else universe):
        yield f"flip {bit}", required ^ {bit}


def signatures(rule, universe, pooled):
    return [(kind, frozenset(plan), accepts(rule, plan))
            for kind, plan in contrasts(rule, universe, pooled)]


def compare(probes, reference):
    return [kind for kind, plan, expected in probes if accepts(reference, plan) != expected]


def views(row, rule, universe):
    """Post-hoc probe budgets. Never replace the candidate or use the rubric here."""
    p, n = rule
    stated = p | n
    mentioned = stated | {r["edge"].replace("!", "") for r in row["candidate_restrictions"]}
    crossed = {a[0] + b[1:] for a in mentioned for b in mentioned}
    assert stated <= mentioned <= crossed <= universe
    return {key: signatures(rule, slots, False)
            for key, slots in (("proposal", stated), ("all_channels", mentioned),
                               ("recombine", crossed), ("full", universe))}


def recover(anchor, universe, judge):
    """Upper bound with a perfect supplied binary judgment for each alternative."""
    assert judge(anchor)
    constrained = {a for a in universe if not judge(anchor ^ {a})}
    return (anchor & constrained, constrained - anchor)


def audit():
    universe = vocabulary()
    assert len(universe) == 36
    saved = read(ARCHIVE / "review-evidence.json")
    raw = read(ARCHIVE / "second-predictions.json")[80:]
    totals, costs, rows = Counter(), Counter(), []
    budgets, missed, coverage, omitted = Counter(), {}, Counter(), Counter()
    no_anchor = {}
    for i, (row, old, (source, text, edges)) in enumerate(zip(saved, raw, labels(), strict=True)):
        assert row["text"] == text and set(row["proposal"]) == set(old["candidate"])
        assert not row["authorized"] and row["permission"] is None
        proposed = split(row["proposal"])
        p, n = proposed
        conflict = p & n
        assert p | n <= universe
        if not conflict:
            small = signatures(proposed, universe, True)
            panels = views(row, proposed, universe)
            local = panels["full"]
            costs[len(small)] += 1
            assert len(local) == 1 + len(universe)
        # Compare only after both probe sets have been fixed.
        ref = split(edges)
        assert not ref[0] & ref[1] and ref[0] | ref[1] <= universe
        totals["rows"] += 1
        totals["unchanged_positive"] += int(p == ref[0])
        totals["unresolved_flag"] += int(bool(row["unresolved"]))
        if conflict:
            assert ref != proposed
            category = "contradiction"
            pooled, single = [], []
        else:
            pooled, single = compare(small, ref), compare(local, ref)
            assert bool(pooled) == bool(single) == (ref != proposed)
            for name, probes in panels.items():
                budgets[name] += len(probes)
                missed.setdefault(name, [])
                no_anchor.setdefault(name, [])
                if not any(accepts(ref, plan) for _, plan, _ in probes):
                    no_anchor[name].append(i)
                if ref != proposed and not compare(probes, ref):
                    missed[name].append(i)
                tested = {kind[5:] for kind, _, _ in probes if kind.startswith("flip ")}
                coverage[name] += int(tested >= ref[0] | ref[1])
                omitted[name] += len((ref[0] | ref[1]) - tested)
            # Separate diagnostic, outside the fixed panel budgets. No human oracle exists.
            anchor = next((x for _, x, _ in local if accepts(ref, x)), None)
            if anchor is not None:
                oracle = lambda x: accepts(ref, x)
                assert recover(anchor, universe, oracle) == ref
                totals["recoverable_with_supplied_judge_and_recenter"] += 1
            if ref == proposed:
                category = "exact"
            elif "base" in pooled:
                category = "base_rejected"
            else:
                category = "base_accepted_but_wrong"
        totals[category] += 1
        if ref != proposed:
            if p == ref[0]:
                totals["same_positive_wrong"] += 1
                totals["same_positive_wrong_conflict"] += int(bool(conflict))
            rows.append(dict(index=i, source=source, text=text, labeled=sorted(edges),
                             proposed=sorted(row["proposal"]), category=category,
                             unresolved=bool(row["unresolved"]), conflict=sorted(conflict),
                             pooled_disagreements=pooled, local_disagreements=single))
    baseline = read(ARCHIVE / "audit.json")["signed"]
    assert totals["exact"] == sum(x["exact"] for x in baseline.values())
    assert totals["rows"] == 432 and len(rows) + totals["exact"] == totals["rows"]
    pooled_cost = sum(k * v for k, v in costs.items())
    views_summary = {name: dict(probes=budget, missed_errors=missed[name],
                                no_accepted_plan=no_anchor[name],
                                rows_covering_all_reference_atoms=coverage[name],
                                untested_reference_atoms=omitted[name])
                     for name, budget in budgets.items()}
    return dict(counts=dict(totals), dimensions=len(universe), panels=views_summary,
                pooled_counts=dict(sorted(costs.items())),
                complete_cost=dict(pooled=pooled_cost, local=sum(costs.values()) * (1 + len(universe))),
                errors=rows)


def finite_check(n=5):
    """Independently enumerate complete truth tables and look for missed discrepancies."""
    universe = frozenset(range(n))
    plans = [frozenset(j for j, b in enumerate(mask) if b)
             for mask in product((False, True), repeat=n)]
    rules = [({j for j, v in enumerate(lits) if v == 1},
              {j for j, v in enumerate(lits) if v == -1})
             for lits in product((-1, 0, 1), repeat=n)]
    tables = [{x: all(bit in x for bit in p) and all(bit not in x for bit in b)
               for x in plans} for p, b in rules]
    assert len({tuple(t.values()) for t in tables}) == len(rules)
    pairs = 0
    for rule, truth in zip(rules, tables, strict=True):
        for plan, accepted in truth.items():
            if accepted:
                assert recover(plan, universe, truth.__getitem__) == rule
        tests = signatures(rule, universe, True)
        assert len(tests) == len(rule[0] | rule[1]) + 1 + int(rule[0] | rule[1] != universe)
        assert all(truth[x] == y for _, x, y in tests)
        for other in tables:
            assert all(other[x] == y for _, x, y in tests) == (truth == other)
            pairs += 1
    # Deliberately break the conjunction assumption. The empty rule accepts all.
    # This alternative rejects only the joint occurrence of 0 and 1 without 2.
    free_rule = (set(), set())
    hidden = lambda x: not ({0, 1} <= x and 2 not in x)
    assert all(hidden(x) == y for pool in (True, False)
               for _, x, y in signatures(free_rule, universe, pool))
    assert hidden({0, 1}) is False
    return dict(bits=n, rules=len(rules), plans=len(plans), ordered_pairs=pairs,
                missed_interaction="0 and 1 together without 2", differing_plans=sum(not hidden(x) for x in plans))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    result = audit()
    result["finite"] = finite_check()
    print(json.dumps(result, indent=2, ensure_ascii=True))
