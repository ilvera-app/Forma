"""Independent arithmetic, scoped translation, and deliberately incorrect artifacts."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from itertools import product
import random
import time

from forma.concepts import INT, BOOL, Term, arg, literal, execute, same
from forma.paths import HOME, require, save, sha
from forma.proof import translation, wasm_expression, python_expression, direct
from forma.targets import emit, Unit, guest, I64

FOLDER = HOME / "results/translation"
SCHEDULE = tuple(product(range(-3,4), range(-3,4), [False, True]))


def generate(n=240):
    rnd = random.Random(16540)
    a, b, t = arg(0), arg(1), arg(2)

    def form(depth, truth=False):
        if depth <= 0:
            return (rnd.choice([t, literal(False), literal(True)]) if truth
                    else rnd.choice([a, b, a, b, literal(-2), literal(3)]))
        if truth:
            op = rnd.choice(["choose","invert","both","either","equal","different",
                             "at_least","above","at_most","below"])
        else:
            op = rnd.choice(["choose","combine","product","difference","smaller","larger",
                             "negate","magnitude"])
        def child(flag=False):
            return form(depth-1,flag)
        if op == "choose":
            return Term(op,(child(True),child(truth),child(truth)))
        if op in ("magnitude","negate","invert"):
            return Term(op,(child(truth),))
        flag = op in ("both","either") or op in ("equal","different") and bool(rnd.randrange(2))
        return Term(op,(child(flag),child(flag)))

    unique = {}
    while len(unique) < n:
        term = form(rnd.randint(1,4), bool(rnd.randrange(2)))
        if execute(term, SCHEDULE) is not None:
            unique[term.identity] = Unit("routine", ("a","b","use"), term, SCHEDULE)
    return list(unique.values())


def sweep():
    units = generate()
    all_proofs = []
    observed = 0
    full = Counter()
    certified = Counter()
    comparisons = Counter()
    disagreements = Counter()
    examples = []
    types = (INT,INT,BOOL)
    for start in range(0,len(units),10):
        group = units[start:start+10]
        rows, receipt = guest().evaluate(group)
        require(receipt["state"]=="ran", "Isolated reader unavailable")
        for u, y in zip(group, rows, strict=True):
            raw = emit(u.name,u.term,types)
            decoded = python_expression(u.text(),u.name,u.names,types)
            math = [direct(decoded,r) for r in u.inputs]
            expected = execute(u.term, u.inputs)
            actual, _ = raw.run(u.inputs)
            require(y is not None and all(same(v,x) and same(v,w) and same(v,z)
                  for v,x,w,z in zip(expected,y,actual,math,strict=True)), "Concrete disagreement")
            observed += len(y)
            report = translation(u,raw,u.inputs)
            all_proofs.append(dict(concept=u.term.code,results=report))
            full[report["attempts"][0]["outcome"] if report["attempts"] else "unsupported"] += 1
            certified[str(report.get("proved","none"))] += 1
            comparisons.update(r.get("method","inconclusive") for r in report["attempts"])
            for p in report["attempts"]:
                if p.get("witness"):
                    detail = p["witness"]
                    if abs(detail["python_math"]).bit_length()<=128:
                        examples.append((replace(u,inputs=[detail["arguments"]]),detail))
        if start % 50 == 0:
            print(start,certified,flush=True)
    for start in range(0,len(examples),10):
        part = examples[start:start+10]
        rows, receipt = guest().evaluate([e for e,w in part])
        for (u,w), actual in zip(part,rows,strict=True):
            require(actual is not None and same(actual[0],w["python_math"])
                    and not same(actual[0],w["measured_wasm"]), "Failed to confirm mismatch")
            disagreements["repeated_in_cpython"] += 1
    save(FOLDER/"translations.json",all_proofs)
    return dict(programs=len(units), concrete=observed, full=dict(full), certified=dict(certified),
                methods=dict(comparisons), counterexamples=dict(disagreements),
                covered=sum(p["results"]["covered"] for p in all_proofs))


def wrong():
    a,b = arg(0),arg(1)
    domain = tuple(product(range(-3,4),repeat=2))
    base = Term("product",(a,b))
    u = Unit("compute",("a","b"),base,domain)
    correct = emit(u.name,base,[INT,INT])
    cases = []
    for i in range(-73,77):
        if abs(i)<=3:
            continue
        model = Term("choose",(Term("equal",(a,literal(i))),Term("combine",(base,literal(1))),base))
        altered = replace(correct,binary=emit(u.name,model,[INT,INT]).binary)
        require(correct.run(domain)[0]==altered.run(domain)[0], "Too easy")
        check = translation(u,altered,domain)
        require(not check["covered"] and any(c.get("witness",{}).get("arguments",[None])[0]==i
                and c["bits"]<=32 for c in check["attempts"]), "Incorrect implementation accepted")
        cases.append(check)
    # Different structure, equal results even on all extremes.
    identity = Unit("compute",u.names,a,domain)
    swap = Term("smaller",(Term("larger",(a,b)),a))
    equivalent = translation(identity,emit(u.name,swap,[INT,INT]),domain)
    require(equivalent.get("proved")==64, "Structure is not semantics")
    limits = translation(u,correct,domain)
    require(limits.get("proved")==32 and limits["attempts"][0].get("witness"), "Lost counterexample")
    outside = translation(u,correct,[(2**32,0)])
    require(not outside["covered"] and outside["proved"]==32, "Scope does not cover examples")
    reversed_name = replace(correct,name="bad")
    bad = [replace(correct,binary=correct.binary[:-1]),replace(correct,binary=correct.binary+b"\0"),
           reversed_name,replace(correct,output=BOOL),replace(correct,inputs=(BOOL,INT))]
    for m in bad:
        require("unsupported" in translation(u,m,domain),"Wrong interface")
    for x in (I64[0], I64[1], -(2**32), -8193, -64, -1, 0, 63, 64, 2**31):
        k = replace(u,term=literal(x))
        require(translation(k,emit(u.name,k.term,[INT,INT]),domain).get("proved")==64,"Signed constants")
    save(FOLDER/"counterexamples.json",cases)
    return dict(hidden_mutations=len(cases),small_grid_agreements=len(cases)*len(domain),
                found=sum(not r["covered"] for r in cases),wrong_interfaces_held=len(bad),
                identity=equivalent,charge=limits,examples_outside_release_box=outside)


if __name__ == "__main__":
    start = time.monotonic()
    report = dict(registered=sha(HOME/"studies/TRANSLATION.md"),
                  sources={f:sha(HOME/f) for f in ("forma/proof.py","forma/targets.py","forma/python_edge.py",
                           "forma/deliberate.py","studies/translation.py")})
    report["sweep"] = sweep()
    report["wrong"] = wrong()
    report["seconds"] = round(time.monotonic()-start,3)
    print(report["sweep"],report["wrong"]["found"],report["seconds"])
    save(FOLDER/"results.json",report)
