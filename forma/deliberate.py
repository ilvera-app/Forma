"""Explore behavior, evaluate crafts and obligations, assemble a joint decision."""
from __future__ import annotations

from dataclasses import dataclass,field
import heapq
import itertools
import math
import time

import numpy as np

from .concepts import Term,kind,same,execute,Outside
from .intent import Goal
from .paths import canonical,require,key,digest
from .imagine import Situation,propose,rerank_features,diversity,generalization,Unobserved
from .python_edge import definition,needs_binding
from .targets import Unit,guest,finite
from .taste import text_style,fit_hint,Panel
from .reason import guide,interventions,distinguish,grid
from .effects import overlay,impact,changes,Connections
from .requirements import examine
from .quality import plan as compose_plan,default_models


@dataclass
class Option:
    term:Term
    program:str
    trace:dict
    latent:np.ndarray
    utility:float
    measures:dict=field(default_factory=dict)
    candidate:str|None=None

    def summary(self):
        return dict(**self.trace,unit=self.program,scores=self.measures,utility=self.utility)


@dataclass
class Board:
    goal:Goal
    sit:Situation
    options:list
    search:object
    taste:dict
    questions:list
    recalled:list
    invalid:list
    origin:str|None=None

    def describe(self):
        result=self.search
        return dict(goal=self.goal.name,calls=len(self.sit.rows),source=self.goal.identity,origin=self.origin,
                    alternatives=[c.summary()for c in self.options],skipped=self.invalid,
                    useful_near_misses=[p.outline() for p in result.alternatives[:2]],
                    imagined_checks=self.questions,attitude=self.taste,recalled=self.recalled,
                    search=dict(evaluated=result.evaluated,offered=result.offered,concepts=result.concepts,
                                rounds=result.rounds,stop=result.reason))


def similarity(program,typical):
    if not typical:
        return .5
    x=text_style(program)
    z=text_style(typical)
    return 1-float(np.linalg.norm(x-z)/(np.linalg.norm(x)+np.linalg.norm(z)+1.e-6))


def imagine(goal,mind,library,project,brief,word_view,control,scope,panel,preferences,skills,
            method="shared",maximum=6,deadline=None,*,requirements=(),readings=(),extended=True,subject=None):
    sit=Situation(goal.examples)
    source=goal.old.term if goal.old else None
    recalled,reasons=library.suggest(mind,sit,word_view,skills,method="off" if method=="no_memory"else"full")
    estimation={}
    if extended and method not in ("literal","random"):
        from .continuity import lookup,competitors
        previous=lookup(skills,subject,goal)if method!="no_memory"else None
        anchor=Term.read(previous["relation"])if previous else None
        if anchor:
            reasons.append(dict(plan=anchor.identity,scope="earlier decision on this subject",
                            source=previous["ancestry"],verified_here=False,support=previous["support"]))
        used=0
        if not anchor and method=="shared" and control.get("revisit",True)and control["attempts"]>=24:
            from .conservation import revisit
            anchor,alternatives,revision,used=revisit(sit,recalled,reasons,skills,
                                       min(4,control["attempts"]//12),deadline)
            if revision:
                reasons.append(revision)
                recalled=[*alternatives,*recalled]
        projection_cost=0
        if not anchor and method=="shared"and control["attempts"]>=24:
            from .sequence import adapt
            derived,links,projection_cost=adapt(sit,skills,min(12,control["attempts"]//12),deadline)
            if derived:
                recalled=[*derived,*recalled]
                reasons.extend(links)
        grounding,quality=default_models()
        if hasattr(mind,"branch"):
            quality=mind.branch("survive")
        result,estimation=compose_plan(mind,sit,brief,word_view,source,recalled,control["attempts"]-used-projection_cost,
                                    control["exploration"],method,deadline,models=(grounding,quality),prior=anchor,
                                    retain=bool(previous),decompose=control.get("decompose","off"),
                                    patterns=control.get("patterns","off"),others=competitors(previous,goal)
                                    if previous and method=="shared"and control.get("reopen",False)else (),
                                    quantities="full"if control.get("quantities")else "off",spread=True)
        if projection_cost:
            result.evaluated+=projection_cost
            result.offered+=projection_cost
            result.rounds.insert(0,dict(step=0,mode="test new readout of measured dynamics",
                                     used=projection_cost,offered=projection_cost,options=len(derived)))
        if used:
            result.evaluated+=used
            result.offered+=used
            result.rounds.insert(0,dict(step=0,mode="compare earlier explanations",used=used,offered=used,
                                    changed=bool(anchor)))
    else:
        result=propose(mind,sit,source,recalled,budget=control["attempts"],method=method,
                       curiosity=control["exploration"],deadline=deadline,max_matches=maximum*2)
    chosen=[]
    proposals=[]
    rejected=[]
    for p in result.matches:
        try:
            code=definition(goal.name,goal.names,p.t)
        except ValueError as err:
            rejected.append(dict(id=p.t.identity,reason=str(err)))
            continue
        constraints=examine(code,requirements,readings)
        if not constraints["permitted"]:
            rejected.append(dict(id=p.t.identity,reason="method constraint",evidence=constraints))
            continue
        if code not in proposals:
            chosen.append(p)
            proposals.append(code)
            if len(chosen)==maximum:
                break
    if not chosen:
        return Board(goal,sit,[],result,{},[],reasons,rejected)
    reference=goal.old.declaration if goal.old else ""
    styles=[text_style(s) for s in proposals]
    hints=[fit_hint(brief,t,reference)for t in proposals]
    if hasattr(panel,"traits"):
        axes=panel.traits([s.encode()for s in proposals])
        taste=panel.assess(mind,styles,hints,scope,preferences,traits=axes)
    else:
        taste=panel.assess(mind,styles,hints,scope,preferences)
    blind=[Unobserved(c.t) for c in chosen]
    facts=rerank_features(sit,blind,source)
    prediction=generalization(mind,sit,chosen)
    before=execute(source,sit.rows) if source else None
    continuity=None
    if before is not None:
        original=Situation(list(zip(sit.rows,before,strict=True)))
        continuity=mind.read("preserve",rerank_features(original,blind,source))
    repairs=mind.read("repair",facts)
    labels=[]
    base_names=[{n.name for n in source.parts()}] if source else []
    options=[]
    for i,p in enumerate(chosen):
        craft=taste["estimate"][i]
        novelty=diversity(p,base_names)
        # A description pays for each operation. A long expression should not
        # become effectively free just because it has already grown large.
        cost=math.log2(1+p.t.size)/3.
        fit=similarity(proposals[i],reference)
        changed=bool(source and p.t.identity!=source.identity)
        expectation=estimation.get(p.t.identity)
        work=expectation["probability"] if expectation else float(prediction.p[i])
        survives=float(continuity.p[i]) if continuity is not None else .5
        improves=float(repairs.p[i])
        technical=.64*work+.18*(survives+improves) if source else work
        audience=.68*craft+.32*fit
        if method=="no_taste":
            audience=.5
        utility=.61*technical+.21*audience-.18*cost+.11*control["innovation"]*novelty
        if expectation:
            utility=.78*expectation["weight"]+.15*audience+.10*technical+.05*novelty*control["innovation"]
        if source and not changed:
            # When the observations require no change, prefer preserving working behavior.
            utility+=.8
        if method in ("literal","random"):
            utility=-float(p.t.size) if method=="literal" else -float(i)
        limits=examine(proposals[i],requirements,readings)
        if limits["preference"] is not None:
            utility+=.15*limits["preference"]
        rating=dict(estimated_reliability=work,preservation=survives if continuity else None,
                    method=limits,comparison=expectation,
                    repair=improves if source else None,craft=craft,fit=fit,novelty=novelty,cost=cost,
                    disagreement=taste["disagreement"][i],opinion=i)
        options.append(Option(p.t,proposals[i],p.outline(),prediction.latent[i],float(utility),rating))
    options.sort(key=lambda c:(-c.utility,c.term.size,c.term.identity))
    probes=guide(sit,[c.term for c in options],mind,control,maximum=1+int(control["verify"]*4))
    for q in probes:
        q["concepts"]=[c.term.identity for c in options]
    return Board(goal,sit,options,result,taste,probes,reasons,rejected)


def register(scene,intent_id,board):
    board.origin=scene.relate("expected behavior","intent",board.goal.describe(),dict(brief=intent_id))
    # Reconsider the predicted favorite if a cheaper candidate has the same
    # mathematical effect. Preserve the comparison and its exact domain.
    if board.options:
        favorite=board.options[0]
        old=board.goal.old.term if board.goal.old else None
        args=tuple(t.identity for t in old.args) if old else ()
        def compactness(c):
            moved=bool(args and args!=tuple(t.identity for t in c.term.args))
            return c.term.size,moved
        for item in sorted(board.options,key=compactness):
            if compactness(item)>=compactness(favorite):
                break
            test=distinguish(favorite.term,item.term,tuple(kind(x)for x in board.sit.rows[0]))
            scene.relate("compare forms","measurement",test,dict(goal=board.origin))
            if test["result"]=="equivalent within bound":
                item.measures.update(equivalence=test,prior_score=item.utility)
                item.utility=favorite.utility+.000001
                board.options.sort(key=lambda c:-c.utility)
                break
    for c in board.options:
        c.candidate=scene.relate("change","hypothesis",c.summary(),dict(goal=board.origin),latent=c.latent)
        scene.relate("expected quality","prediction",c.measures,dict(change=c.candidate))
        scene.matter(c.candidate,[("generated expression matches input examples",True),
                                  ("operator and call obligations",True),
                                  ("emitted Python matches examples",True),
                                  ("emission agrees with simulation",True)])
    for question in board.questions:
        scene.relate("different consequences","simulation",question,
                     {f"option{j}":c.candidate for j,c in enumerate(board.options)})


def verify(scene,boards,control):
    """Check all short-listed units in the same disposable guest, once per deliberation."""
    queue=[]
    for b in boards:
        probes=[tuple(q["call"])for q in b.questions]
        extra=interventions(b.sit,limit=1+int(control["verify"]*7))
        for row in extra:
            if key(row)not in {key(x) for x in probes}:
                probes.append(row)
        for option in b.options:
            valid=[r for r in probes if execute(option.term,[r]) is not None]
            unit=Unit(b.goal.name,b.goal.names,option.term,(*b.sit.rows,*valid))
            queue.append((b,option,unit))
    if not queue:
        return {},dict(state="no executable proposals")
    units=[u for b,c,u in queue]
    try:
        replies,receipt=guest().evaluate(units)
    except (ValueError,TypeError,OverflowError)as err:
        replies=[None]*len(queue)
        receipt=dict(state="unsupported batch",reason=str(err))
    outcomes={}
    for (board,c,unit),response in zip(queue,replies,strict=True):
        sit=board.sit
        predicted=execute(c.term,unit.inputs)
        expected=sit.target
        basic=bool(predicted is not None and all(same(v,t)for v,t in zip(predicted[:len(expected)],expected,strict=True)))
        matches=all(same(v,t)for v,t in zip(response[:len(expected)],expected,strict=True)) if response is not None else None
        same_behavior=(all(same(v,t)for v,t in zip(predicted,response,strict=True))
                       if response is not None and predicted is not None else None)
        scene.measure(c.candidate,"generated expression matches input examples",basic,"concept-execution",
                      dict(inputs=sit.source,result=predicted,concept=c.term.identity))
        signed=c.measures["method"]["constraints"]
        check=examine(unit.text(),[{k:v for k,v in c0.items()if k in ("symbol","required","source","confirmed")}
                                   for c0 in signed])
        scene.measure(c.candidate,"operator and call obligations",check["permitted"],"emitted syntax",check)
        proof=dict(run=receipt.get("program"),code=digest(unit.text().encode()),inputs=unit.inputs,
                   target=expected,output=response,interpreter=receipt.get("interpreter"))
        scene.measure(c.candidate,"emitted Python matches examples",matches,"guest",proof)
        scene.measure(c.candidate,"emission agrees with simulation",same_behavior,"comparison",dict(
                      proof=key(proof),predicted=predicted,observed=response))
        outcomes[c.candidate]=dict(decision=scene.assess(c.candidate),proof=proof,
                               probes=len(unit.inputs)-len(expected),examples=len(expected))
    return outcomes,receipt


def combinations(choices,maximum):
    """Lazy best-first joint plans. The invitation to combine does not force a full product."""
    if not choices or any(not c for c in choices):
        return
    todo=[]
    seen=set()
    def add(ids):
        if ids in seen:
            return
        seen.add(ids)
        heapq.heappush(todo,(-sum(o[i].utility for i,o in zip(ids,choices)),ids))
    add((0,)*len(choices))
    for j in range(maximum):
        if not todo:
            break
        score,ids=heapq.heappop(todo)
        yield tuple(c[i]for c,i in zip(choices,ids))
        for i,k in enumerate(ids):
            if k+1<len(choices[i]):
                add((*ids[:i],k+1,*ids[i+1:]))


def select(boards,checks,direction):
    usable=[]
    for board in boards:
        items=[c for c in board.options if checks[c.candidate]["decision"]["satisfied"]]
        forced=direction.get(board.goal.name)
        if forced:
            if forced=="shortest" and items:
                items=[min(items,key=lambda c:(c.term.size,-c.utility))]
            elif forced=="closest" and items:
                items=[max(items,key=lambda c:c.measures["fit"])]
            else:
                items=[c for c in items if c.term.identity==forced]
        usable.append(items)
    return usable


def decide(scene,project,boards,checked,protected=(),direction=None,maximum=24,watch=()):
    """A joint intervention may reveal a conflict even when every unit passed separately."""
    trials=[]
    targets={(b.goal.path,b.goal.name)for b in boards}
    memory={}
    def explore(instructions):
        choices=select(boards,checked,instructions)
        if not set(instructions).issubset({b.goal.name for b in boards}):
            return None
        for items in combinations(choices,maximum):
            ids=tuple(c.candidate for c in items)
            if ids in memory:
                if memory[ids] is not None:
                    return memory[ids]
                continue
            plans=list(zip([b.goal for b in boards],[c.term for c in items]))
            profile=dict(plans=list(ids),goals=[b.goal.name for b in boards],source=project.revision)
            candidate=scene.relate("joint realization","hypothesis",profile,
                                   {f"participant{k}":c.candidate for k,c in enumerate(items)})
            scene.matter(candidate,[("compiles in scope",True),("mapped assertions agree",True),
                                   ("read-only obligations met",True),
                                   ("earlier successes retained",True)])
            profile["candidate"]=candidate
            branch=None
            try:
                branch=overlay(project,plans,protected)
            except (TypeError,ValueError,UnicodeError,IndexError,RecursionError)as err:
                profile["error"]=str(err)
            scene.measure(candidate,"compiles in scope",branch is not None,"source compiler",
                          dict(source=project.revision,target=branch.revision if branch else None,
                               reason=profile.get("error"),protected=list(protected)))
            if branch:
                emission={(b.goal.path,b.goal.name):t.term for b,t in zip(boards,items,strict=True)
                          if needs_binding(t.term)}
                evidence=impact(project,branch,targets,emitted=emission)
                after=evidence["after"]
                profile["effects"]=evidence
                observer=Connections(branch,emission)
                watched=[]
                for g in watch:
                    for row,y in g.examples:
                        z=observer.observe(g.path,g.name,row)
                        watched.append(dict(path=g.path,name=g.name,args=row,expected=y,observed=z,
                                            correct=same(y,z) if z is not None else None))
                ok=[w["correct"] for w in watched]
                evidence["protected_checks"]=watched
                scene.measure(candidate,"read-only obligations met",
                              False if False in ok else None if None in ok else True,
                              "static call composition",dict(revision=branch.revision,rows=watched))
                scene.measure(candidate,"mapped assertions agree",
                    False if after["failed"] else None if after["undecided"]or after["cap"] else True,
                    "static call composition",dict(revision=branch.revision,rows=after["checks"],
                                                   outside=after["unresolved_ownership_or_syntax"]))
                scene.measure(candidate,"earlier successes retained",
                    False if evidence["regressions"] else None if evidence["lost"]else True,
                    "comparison",dict(lost=evidence["lost"],regressions=evidence["regressions"],
                                      before=project.revision,after=branch.revision))
                profile["revision"]=branch.revision
            profile["decision"]=scene.assess(candidate)
            trials.append(profile)
            memory[ids]=None
            if profile["decision"]["satisfied"]:
                memory[ids]=(branch,items,profile)
                return memory[ids]
        return None
    recommended=explore({})
    selected=explore(direction)if direction else recommended
    return recommended,selected,trials


def explain(trials,protected):
    """Report a specific counterexample from an actual rejected branch.

    Roles describe a dependency, not necessarily causal blame. A single
    counterexample can refute a proposal without proving impossibility.
    """
    attempts=[t for t in trials if t.get("effects")]
    if not attempts or any(t["decision"]["satisfied"]for t in trials):return [],[],None
    known=set(protected)
    def order(t):
        m=t["effects"]
        rows=m.get("protected_checks",[])+m["after"]["checks"]
        return (sum(r["correct"]is None for r in rows),sum(r["correct"]is False for r in rows),
                len(m["lost"]),len(m["regressions"]))
    representative=min(attempts,key=order)
    records=representative["effects"]
    ledger=[]
    messages=[]
    query=None
    def brief(x):
        text=repr(x)
        return text if len(text)<76 else text[:72]+" ..."

    def record(row,direct):
        nonlocal query
        if row["correct"]is True:return
        label=row["name"]
        call=label+"("+", ".join(brief(a)for a in row["args"])+")"
        tied=[d for d in row.get("roles",[])if d[0]in known]
        expected=brief(row["expected"])
        observed=brief(row.get("observed"))if row["correct"]is False else "unknown"
        item=dict(candidate=representative["candidate"],revision=representative["revision"],
                  scope="static call composition",protected=direct,dependency=tied,claim=row)
        ledger.append(item)
        location=row["path"]+(" line "+str(row["line"]) if "line"in row else "")
        message=("Protected " if direct else "Caller check ")+call+" in "+location
        if row["correct"] is False:
            message+=" expected "+expected+", predicted "+observed+"."
        else:
            message+=" expected "+expected+". Its result could not be established."
        if tied:
            message+=" Uses protected "+", ".join(sorted(set(x[1]for x in tied)))+"."
        messages.append(message)
        if query is None:
            query=("Can "+call+" meet its example while "+location+" stays protected?"
                   if direct else "What explains the discrepancy in "+call+"?")
    for group,direct in ((records.get("protected_checks",[]),True),(records["after"]["checks"],False)):
        for row in sorted(group,key=lambda v:v["correct"]is None):
            if row["correct"]is not True:
                record(row,direct)
                break
    if records["after"]["cap"]:messages.append("The caller check reached its limit.")
    if records["lost"]:messages.append("A previously demonstrated result is now unverified.")
    return ledger,messages,query


def render_targets(branch,boards,chosen,*,radius=4):
    """Return real artifact bytes for the isolated branch. Missing backends remain visible."""
    data={}
    evidence=[]
    for b,c in zip(boards,chosen,strict=True):
        goal=b.goal
        item=dict(name=goal.name,path=goal.path,revision=branch.revision,relation=c.term.identity,
                  unit=digest(c.program.encode()),binding=branch.manifest[goal.path])
        data[f"units/{goal.name}.py"]=c.program.encode()
        inputs=b.sit.rows
        types=tuple(kind(x)for x in inputs[0])
        others=[p for p in b.options if p is not c]
        if others:
            item["comparison"]=distinguish(c.term,others[0].term,types)
        domain=grid(types,radius)
        unit=Unit(goal.name,goal.names,c.term,inputs)
        try:
            rows=list({key(r):r for r in [*inputs,*domain]}.values())
            binary,stats=finite(unit,rows)
            stats.update(grid_radius=radius if domain else None,grid_count=len(domain),
                         measured_examples=len(inputs))
            if stats["equivalent"]:
                from .proof import translation
                proof=translation(unit,binary,rows)
                require(proof["python"]==item["unit"] and proof["wasm"]==stats["wasm"],
                        "A different unit was compared")
                stats["translation"]=proof
                stats["exported"]=proof["covered"]
                if proof["covered"]:
                    data[f"units/{goal.name}.wat"]=binary.wat.encode()
                    data[f"units/{goal.name}.wasm"]=binary.binary
                    data[f"units/{goal.name}.scope.json"]=canonical(proof)
            item["wasm"]=stats
        except Outside as err:
            item["wasm"]=dict(equivalent=None,unsupported=str(err))
        evidence.append(item)
    return data,evidence
