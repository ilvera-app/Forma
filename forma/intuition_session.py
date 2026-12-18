"""Opt-in fast inference on a versioned simulator. Cached routes never count as observations."""
from . import agency,certified,deliberation,dynamics as d,intuition,latent_session
from . import predictive_session as ps,reflex,signal_repair
from .paths import canonical,digest,key,require,sha
from .world import Scene


class Session:
    def __init__(self,history,project,revision,observe):
        require(project and revision and callable(observe),"Missing simulator")
        self.history=history
        self.project=project
        self.observe=observe
        self.version=key([revision,sha(__file__),sha(certified.__file__),sha(intuition.__file__),
                          sha(reflex.__file__),sha(intuition.POLICY)])
        self.engine,self.build,self.source=latent_session.scope(project,self.version)
        self.index=None
        self.identity=None

    def _memory(self):
        return self.history.recall(self.project,"dynamics",{}).get(self.source,{}).get("packet")

    def _index(self,k):
        require(k and k["source"]==self.source and k["digest"]==deliberation.digest_packet(k)["digest"],
                "Unknown or changed knowledge")
        if not k.get("model") or k.get("conflicts") or k.get("disputed") or not deliberation.assess(k)["stable"]:
            self.index=self.identity=None
            return None
        m=d.Dynamics.restore(k["model"])
        require(all(m.forecast(x)==y for x,y in k["records"]),"Inconsistent model")
        if self.identity!=m.identity:
            self.index=reflex.Index(m)
            self.identity=m.identity
        return self.index

    def _record(self,request,k,candidate,observations,passed,updated,action):
        h=self.history
        ep=h.begin(self.project,self.engine,request,self.build,dict(scope=self.source),dict(action=action))
        scene=Scene(ep,self.project,self.engine,self.build)
        def step(stage,detail,**kwargs):h.step(h.tip,stage,detail,**kwargs)
        node=scene.relate("frozen belief","hypothesis" if action=="learn" else "recollection",k)
        step("observe",dict(scope=self.source,digest=k["digest"]))
        need=scene.relate("desired effect","intent",request)
        step("interpret",request)
        step("focus",dict(policy=k.get("statistics"),action=action))
        proposal=scene.relate("imagined outcome","prediction",dict(candidate=candidate),dict(model=node,goal=need))
        step("imagine",dict(commitment=key(candidate)))
        scene.matter(proposal,[("fresh replay",True)])
        require(not scene.assess(proposal)["satisfied"],"Forecast promoted to evidence")
        if observations:
            scene.measure(proposal,"fresh replay",bool(passed),"simulator",observations)
        verdict=scene.assess(proposal)
        step("check",dict(actual=observations,verdict=verdict))
        step("decide",dict(checked=verdict["satisfied"],external_changes=0))
        book=dict(h.recall(self.project,"dynamics",{}))
        book[self.source]=dict(packet=updated,last=ep,agenda=[])
        step("remember",dict(saved=updated["digest"]),memory=dict(dynamics=book))
        step("reflect",dict(conflicts=updated["conflicts"],disputed=updated.get("disputed",False)))
        graph=scene.publish()
        Scene.verify(graph)
        raw=canonical(graph)
        step("finish",dict(world=digest(raw),external_changes=0),blobs=[raw])
        return verdict["satisfied"]

    def learn(self,seed=631,checks=24):
        require(24<=checks<=512,"Invalid review size")
        require(not self._memory(),"Already learned. Recall, repair, or use a new source revision.")
        k=certified.acquire(self.observe,self.source,0,seed)
        m=d.Dynamics.restore(k["model"]) if k["model"] else None
        data={tuple(x):y for x,y in k["records"]}
        probes=[]
        person=agency.Character()
        if m and not k["conflicts"]:
            for x in d.judge_paths(3,checks,excluded=data,seed=seed+20007):
                y=d.effect(self.observe(x))
                require(y<4,"Unknown display")
                before=m.forecast(x)
                probes.append([x,before,y])
                data[x]=y
                person.feel(agency.Experience(1.,float(before!=y),.5,1.,1.,float(before==y)))
        errors=sum(not m or m.forecast(x)!=y for x,y in data.items())
        new=deliberation.digest_packet(dict(k,records=list(data.items()),probes=probes,conflicts=errors,
                                        person=person.memory()))
        ok=self._record(dict(checks=checks),k,k["digest"],probes,not errors,new,"learn")
        return dict(checked=ok,queries=k["added"],presses=k["steps"],review=len(probes),conflicts=errors,
                    method=k["method"],decision=k["statistics"]["decision"])

    def run(self,**request):
        k=self._memory()
        reused=self.index is not None
        idx=self._index(k)
        if idx is None:return dict(status="hold",checked=0,reused=False,reason="Missing or contradicted model")
        contract=dict(request,requirements=[v.report() for v in request["requirements"]],
                      throughout=[v.report() for v in request.get("throughout",())],allowed=list(request["allowed"]))
        proposal=idx.policy(**request)
        frozen=key(proposal)
        ok,fresh=ps.replay(k,self.observe,request,proposal) if proposal["plan"] else (False,[])
        require(key(proposal)==frozen,"Proposal changed")
        passed=ok and all(y==p for _,y,p in fresh)
        person=agency.Character(k["person"])
        person.feel(agency.Experience(.5,float(not passed),.5,1.,1.,float(passed) if fresh else None))
        new,errors=ps.revise(k,fresh,person)
        if errors or new.get("disputed"):self.index=self.identity=None
        checked=self._record(contract,k,proposal,fresh,passed,new,"replay")
        return dict(status="checked" if checked else "hold",checked=len(fresh),reused=reused,
                    proposal=proposal,errors=errors)

    def repair(self,**options):
        self.index=self.identity=None
        return signal_repair.repair(self.history,self.project,self.version,self.observe,**options)
