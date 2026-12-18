"""A common, immutable object for decisions, effects, disagreement and expectations.

A relation has an origin, its scope, participating relations, attributes and
an optional view under a particular learned encoding. Re-encoding cannot
rewrite what the relation originally asserted. A consumer chooses which
origins it may use. A guessed or remembered outcome cannot satisfy a need.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import numpy as np

from .history import condition,preserve_power
from .paths import canonical,key,require
from .mind import normalized,DEPTH


class Scene:
    def __init__(self,episode,project,revision,model):
        self.scope=dict(episode=episode,project=project,revision=revision)
        self.model=model
        self.nodes={}
        self.vectors={}
        self.uses=defaultdict(set)
        self.receipts={}
        self.needs={}
        self.query={}

    def relate(self,label,origin,detail,roles=None,*,latent=None):
        require(origin in ("source","intent","hypothesis","simulation","prediction",
                "measurement","recollection","reflection","choice","question","experience"),
                "Unknown origin")
        roles=roles or {}
        require(label and isinstance(roles,dict) and
                all(i in self.nodes for i in roles.values()),"Missing participant")
        body=dict(scope=self.scope,relation=label,origin=origin,roles=roles,detail=detail)
        preserve_power(body)
        packed=canonical(body)
        ident=key(body)
        if ident not in self.nodes:
            self.nodes[ident]=json.loads(packed)
            for i in roles.values():
                self.uses[i].add(ident)
        if latent is not None:
            v=np.asarray(latent,dtype="f")
            require(v.shape==(DEPTH,) and np.isfinite(v).all(),"Missing latent view")
            self.vectors[ident]=dict(model=self.model,point=v.tolist())
        return ident

    def matter(self,change,requirements):
        """Start a decision about one precise candidate. Names have local meaning."""
        require(change in self.nodes and change not in self.needs and len(requirements)>0,
                "Invalid candidate")
        self.needs[change]=list(requirements)
        self.receipts[change]=[]
        ident=self.relate("requires","intent",dict(checks=list(requirements)),dict(candidate=change))
        self.query[change]=ident

    def measure(self,change,name,result,producer,raw):
        require(change in self.query and name in dict(self.needs[change]) and
                (type(result)is bool or result is None) and producer and raw,"Invalid check")
        proof=self.relate("observed","measurement",
                  dict(name=name,result=result,producer=producer,record=raw),
                  dict(candidate=change,requirement=self.query[change]))
        self.receipts[change].append(proof)
        return proof

    def assess(self,change):
        reports=[]
        for i in self.receipts[change]:
            row=self.nodes[i]
            require(key(row)==i and row["origin"]=="measurement" and row["roles"]["candidate"]==change and
                    row["roles"]["requirement"]==self.query[change],"Receipt from a different branch")
            d=row["detail"]
            reports.append((d["name"],d["result"],d["producer"],d["record"]))
        return condition(change,self.needs[change],reports)

    def dependencies(self,source):
        """Invalidate all downstream suggestions and certificates after an upstream change."""
        require(source in self.nodes,"Missing dependency")
        pending=[source]
        seen={source}
        while pending:
            new=self.uses[pending.pop()]-seen
            pending.extend(sorted(new))
            seen.update(new)
        return sorted(seen)

    def nearby(self,latent,limit=3):
        if not self.vectors:
            return []
        ids=list(self.vectors)
        scores=normalized(np.asarray([self.vectors[j]["point"]for j in ids]))@normalized(np.asarray(latent))
        return [dict(id=ids[j],similarity=float(scores[j]))for j in np.argsort(-scores)[:limit]]

    def publish(self):
        obj=dict(scope=self.scope,nodes=self.nodes,learned=self.vectors,encoder=self.model,
                    counts=dict(Counter(n["origin"]for n in self.nodes.values())),
                    obligations=self.query,evidence=self.receipts,permission=None)
        obj["content"]=key(obj)
        return obj

    @classmethod
    def verify(cls,snapshot):
        require(snapshot.get("content")==key({k:v for k,v in snapshot.items()if k!="content"}),
                "Changed world or learned coordinates")
        s=snapshot["scope"]
        nodes=snapshot["nodes"]
        require(set(snapshot["evidence"])==set(snapshot["obligations"]) and snapshot["counts"]==
                dict(Counter(n["origin"]for n in nodes.values())),"Missing records")
        for j,view in snapshot["learned"].items():
            require(j in nodes and view["model"]==snapshot["encoder"] and len(view["point"])==DEPTH
                    and all(type(v)in(float,int)and np.isfinite(v)for v in view["point"]),"Unbound latent view")
        for k,r in snapshot["nodes"].items():
            require(key(r)==k and r["scope"]==s and all(v in snapshot["nodes"] for v in r["roles"].values()),
                    "Lost or changed relationship")
        seen=set()
        for c,i in snapshot["obligations"].items():
            require(i in nodes and nodes[i]["roles"]=={"candidate":c}and
                    nodes[i]["origin"]=="intent"and nodes[i]["relation"]=="requires","Wrong requirement")
            checks=nodes[i]["detail"]["checks"]
            require(checks and len(checks)==len(dict(checks))and all(type(v)is bool for k,v in checks),
                    "Invalid obligation")
            for proof in snapshot["evidence"][c]:
                require(proof in nodes,"Missing receipt")
                receipt=nodes[proof]
                seen.add(proof)
                d=receipt["detail"]
                require(receipt["origin"]=="measurement" and receipt["relation"]=="observed" and
                        receipt["roles"]==dict(candidate=c,requirement=i) and d["name"]in dict(checks)
                        and d["record"] and d["producer"] and type(d["result"])in(type(None),bool),
                        "Wrong evidence")
        require(seen=={k for k,v in nodes.items()if v["relation"]=="observed"} and
                set(snapshot["obligations"].values())=={k for k,v in nodes.items()if v["relation"]=="requires"},
                "An obligation or measurement was omitted")
        preserve_power(snapshot)
        return len(snapshot["nodes"])
