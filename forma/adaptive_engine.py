"""Opt-in expansion inside Forma's original project engineer. The original judge owns acceptance."""
from __future__ import annotations
from dataclasses import replace
import time,threading,ast
from .adaptive import Adaptive,SAFE
from .engine import Engineer,Settings
from .transfer import Library
from .concepts import same
from .python_edge import functions
from .paths import key,canonical,require
from . import unified_search as u


class AdaptiveLibrary(Library):
    def __init__(self,policy=None):
        super().__init__(name="whole-concepts")
        self.student=Adaptive(policy=policy)
        self.trace=[]
        self.brief=""
        self.guard=threading.Lock()
        self.meta=dict(self.meta)
        self.meta["weights"]=key([self.meta["weights"],"adaptive-library-1",getattr(policy,"identity","base")])

    def review_board(self,board):
        # Approximate description length. In particular, do not allow a large tree to
        # bypass scrutiny just because it had a perfect fit on a small sample.
        if len(board.options)<2:return
        smallest=min(c.term.size for c in board.options)
        for option in board.options:
            penalty=.09*(option.term.size-smallest)/(1+len(board.sit.rows)/12)
            option.measures["adaptive_parsimony"]=dict(previous=option.utility,penalty=penalty)
            option.utility-=penalty
        board.options.sort(key=lambda c:(-c.utility,c.term.size,c.term.identity))

    def suggest(self,brain,sit,phrase_view=None,recent=(),limit=12,method="full"):
        old,provenance=super().suggest(brain,sit,phrase_view,recent,limit,method)
        if method!="full" or not 1<=sit.input_n<=4:return old,provenance
        rows=list({key(x):[list(x),y]for x,y in zip(sit.rows,sit.target)}.values())
        if len(rows)<2:return old,provenance
        # The final example reviews proposals. It cannot determine which library routes to retrieve.
        support=rows[:-1]
        stage=[]
        candidates=[]
        start=time.perf_counter_ns()
        for limit0,width,extra in ((550,12,0),(2400,48,950),(7500,96,4600)):
            try:proposals,cost=self.student.derive(support,self.brief,limit0,width,extra)
            except SAFE as exc:
                stage.append(dict(error=type(exc).__name__))
                break
            terms={}
            for p in proposals:
                try:
                    t=p.term or next(functions(p.text)).term
                    if t and t.uses and t.size<=64 and t.depth<20:
                        terms.setdefault(t.identity,(t,p))
                except SAFE+(StopIteration,SyntaxError):continue
            stage.append(dict(width=width,work=cost,candidates=len(terms)))
            if terms:
                candidates=list(terms.values())
                if candidates[0][1].score>=.55 and (len(terms)==1 or candidates[0][1].score-candidates[1][1].score>=.12):
                    break
        proposed=[]
        reasons=[]
        # Cost regularization prevents a high-scoring composite from taking every slot.
        # Keep distinct hypotheses ordered by fit, size and input coverage.
        candidates.sort(key=lambda pair:(.11*pair[0].size-.08*len(pair[0].uses)-pair[1].score,pair[0].size))
        minimum=None
        for t,p in candidates[:limit]:
            if not all(same(u.eval_term(t,x),y)for x,y in rows):continue
            minimum=t.size if minimum is None else min(t.size,minimum)
            if len(proposed)>=2 and t.size>4+minimum:continue
            proposed.append(t.code)
            reasons.append(dict(plan=t.identity,source=key(support),scope="adaptive behavior",roles=sorted(t.uses),
                score=float(p.score),prior=key(p.text),verified_here=False))
        with self.guard:
            self.trace.append(dict(source=sit.source,measurements=len(rows),review=key(rows[-1]),
                stages=stage,candidates=len(proposed),elapsed_ns=time.perf_counter_ns()-start))
        # Reserve room for the original experience and prior project decisions.
        bank=[]
        explanations=[]
        seen=set()
        for value,note in list(zip(proposed[:limit//2],reasons))+list(zip(old,provenance)):
            if key(value) in seen:continue
            seen.add(key(value))
            bank.append(value)
            explanations.append(note)
            if len(bank)>=limit:break
        return bank,explanations


class AdaptiveEngineer(Engineer):
    """Use one instance per session. Decision, path limits, history and replay remain with Engineer."""
    def __init__(self,policy=None):
        super().__init__(library=AdaptiveLibrary(policy))
        self._active=threading.RLock()

    def live(self,history,project,brief,settings=Settings(),**options):
        with self._active:
            self.library.brief=brief
            self.library.trace.clear()
            result=super().live(history,project,brief,settings,**options)
            result.brief["adaptive_search"]=list(self.library.trace)
            result.brief["additional_programs_evaluated"]=sum(r.get("work",0)
                for event in self.library.trace for r in event["stages"])
            return result
