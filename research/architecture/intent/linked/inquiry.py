"""Build a distinguishing question from discrepancies. Pure. No test cases or supervision."""
from itertools import combinations
from binding import digest


def parse(edges):
    positive,negative=set(),set()
    for edge in edges:
        if len(edge)<2 or not edge[0].isdigit() or not edge[1:].removeprefix('!').isalpha():
            raise ValueError('bad signed edge')
        (negative if edge[1]=='!' else positive).add(edge.replace('!',''))
    return frozenset(positive),frozenset(negative)


def fits(graph,plan):
    pos,neg=graph
    return pos<=plan and not neg&plan


def make_contrasts(hypotheses):
    """An exact separating family for the supplied set of satisfiable conjunctions."""
    distinct=sorted({tuple(sorted(x)) for x in hypotheses})
    rules=[parse(edges) for edges in distinct]
    valid={j for j,(p,n) in enumerate(rules) if p.isdisjoint(n)}
    disputes=sorted(set(range(len(rules)))-valid)
    # Start with minimal fitting plans. If two viable interpretations would
    # permit those same plans, a single additional disputed atom separates them.
    plans=set()
    for j in valid:
        p,_=rules[j]
        plans.add(p)
        for k in valid:
            for atom in rules[k][1]-rules[j][1]:
                plans.add(p|{atom})
    pending=set(combinations(sorted(valid),2))
    probes=[]
    while pending:
        def score(plan):
            differing=sum(fits(rules[i],plan)!=fits(rules[j],plan) for i,j in pending)
            return (-differing,len(plan),tuple(sorted(plan)))
        best=min(plans,key=score)
        yes=[i for i in sorted(valid) if fits(rules[i],best)]
        if not -score(best)[0]:
            raise RuntimeError('unseparated alternatives')
        pending={pair for pair in pending if (pair[0] in yes)==(pair[1] in yes)}
        probes.append(dict(plan=sorted(best),compatible=yes))
    return dict(graphs=[list(g) for g in distinct],inconsistent=disputes,probes=probes)


def scope_contrasts(codes):
    """Request a decision on a missing criterion separately from a fact check."""
    live=sorted(set(codes.values()))
    if not live or not set(live)<={0,1,3,15}:
        raise ValueError('unsupported response alphabet')
    # A withheld response leaves the whole supported domain open.
    options=[0,1,3,15] if 0 in live else live
    names=['criterion settled and an exact match would count','same person at another time',
           'a different person at the specified time','a different person at another time']
    for width in range(5):
        for indexes in combinations(range(4),width):
            signatures={tuple(bool(code & (1<<j)) for j in indexes) for code in options}
            if len(signatures)==len(options):
                probes=[dict(case=names[j],bit=j,compatible=[c for c in options if c & (1<<j)])
                        for j in indexes]
                return dict(options=options,probes=probes,evidence=dict(codes),
                            open=0 in live,disputed=len(live)>1)
    raise RuntimeError('unseparated response alternatives')


def issue(context,kind,evidence):
    if not all(context.get(key) for key in ('project','revision','turn','user')):
        raise ValueError('incomplete scope')
    if kind=='signed':
        plan=make_contrasts(evidence.values())
        vetoes={e:sorted(k for k,edges in evidence.items() if e in edges)
                for edges in evidence.values() for e in edges if '!' in e}
        plan.update(restriction_sources=vetoes,proposals=evidence)
        plan['options']=[j for j in range(len(plan['graphs'])) if j not in plan['inconsistent']]
    elif kind=='receipt':
        plan=scope_contrasts(evidence)
    else:
        raise ValueError('unsupported inquiry')
    return dict(kind=kind,source=digest([context,kind,evidence]),state=plan,permission=None,confirmed=[])


def revise(record,context,evidence,answers):
    """Conditional filter only. The caller must separately authenticate any new evidence."""
    if record!=issue(context,record['kind'],evidence):
        raise ValueError('stale or modified record')
    state=record['state']
    options=set(state['options'])
    for i,yes in answers.items():
        if type(i)!=int or not 0<=i<len(state['probes']) or type(yes)!=bool:
            raise ValueError('unsupported answer')
        group=set(state['probes'][i]['compatible'])
        options=options&group if yes else options-group
    return dict(source=record['source'],answers=sorted(answers.items()),remaining=sorted(options),
                reopen=not options,confirmed=[],permission=None)
