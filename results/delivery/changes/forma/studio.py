"""Explore a small visual design space. Styles are programs, measurements are outcomes.

The supplied grammar controls the layout and drawing family. A learned panel
sees actual viewport pixels. It has no access to the browser's technical verdict
during fitting. No claim is made that the highest-scoring sketch is beautiful.
"""
from __future__ import annotations

from dataclasses import dataclass,asdict,replace
import time
from pathlib import Path
import random
import subprocess
import tempfile

import numpy as np

from .agency import Character
from .paths import HOME,STATE,key,read,sha,require,digest,canonical
from .printshop import Direction,ART,LAYOUT,page as print_page
from .review import Artifact,compare,consider
from .perception import Population
from .mind import Mind


@dataclass(frozen=True)
class Page:
    brand:str="Lowwater"
    headline:str="Time on the tide"
    copy:str="A field journal of small ferries, quiet crossings and the people who make them possible."
    issue:str="Issue 01   /   North Sea"

    def __post_init__(self):
        require(all(0<len(t)<=limit for t,limit in zip(asdict(self).values(),[36,48,210,48])),"Brief is too long")


@dataclass(frozen=True)
class Design:
    hue:int
    shift:int
    dark:bool
    reverse:bool
    columns:int
    size:int
    serif:bool
    wave:int
    period:int
    height:int
    lines:int
    art:str='horizon'
    layout:str='spread'

    @classmethod
    def initial(cls,rng):
        return cls(rng.randrange(360),rng.randint(65,185),bool(rng.getrandbits(1)),bool(rng.getrandbits(1)),
                   rng.randint(39,58),rng.randint(76,132),bool(rng.getrandbits(1)),rng.randint(0,2),
                   rng.randint(22,72),rng.randint(14,86),rng.randint(12,40),rng.choice(ART),rng.choice(LAYOUT))

    def vary(self,rng,explore):
        genes=asdict(self)
        other=asdict(self.initial(rng))
        for k in rng.sample(list(genes),2+round(explore*4)):
            genes[k]=other[k]
        return Design(**genes)


def render(page,plans):
    STATE.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STATE)as tmp:
        folder=Path(tmp)
        for i,p in enumerate(plans):
            (folder/f"{i}.html").write_bytes(print_page(page,p).encode())
        proc=subprocess.run(["node",str(HOME/"forma/camera.cjs"),tmp,str(len(plans))],
                            capture_output=True,timeout=140)
        require(proc.returncode==0,proc.stderr.decode("utf8","replace")[:580])
        checked=read(folder/"camera.json")
        require(len(checked)==len(plans),"Missing viewport")
        for i,(p,test) in enumerate(zip(plans,checked,strict=True)):
            markup=(folder/f"{i}.html").read_bytes()
            require(digest(markup)==test["source"],"Printed document changed")
            frames={}
            passall=True
            for record in test["observations"]:
                w=record["width"]
                image=(folder/f"{i}-{w}.png").read_bytes()
                require(record["image"]==digest(image),"Changed observed viewport")
                frames[w]=image
                facts=record["metrics"]
                valid=(facts["scroll"]<=w+1 and not facts["overlaps"]and
                    not any(v["hidden"] or v["left"]<-.1 or v["right"]>w+.1 for v in facts["boxes"])
                    and facts["heading"]==page.headline and facts["note"]==" ".join(page.copy.split())
                    and len(facts["contrast"])>=3
                    and min(facts["contrast"])>=4.5)
                passall=passall and valid
            require(set(frames)=={375,1200},"Incomplete screen sizes")
            test.update(within_bounds=passall,design=asdict(p),
                        check="two widths, heading, named boxes and solid text contrast")
            yield p,markup,frames,test


def design(history,project="Lowwater",brief="Consider two contrasting cover directions.",
           page=Page(),person="owner",*,count=5,direction=None,seed=217,mind=None,constraints=Direction(),context=None):
    """Make alternatives, render, learn which ones to revisit and compare the actual results."""
    require(2<=count<=12,"Sketch budget")
    start=time.monotonic()
    model=mind or Mind()
    panel=Population("visual")
    scope=key([project,person,"visual",panel.identity])
    old=history.recall(project,"preferences",{}).get(scope)
    c=Character(history.recall(project,"signals"))
    controls=c.control()
    rng=random.Random(seed)
    art=rng.sample(ART,len(ART))
    layouts=rng.sample(LAYOUT,len(LAYOUT))
    plans=[constraints.restrict(replace(Design.initial(rng),art=art[i%len(art)],layout=layouts[i%len(layouts)]))
          for i in range(count)]
    stage=list(render(page,plans))
    def choices(stage):
        return [Artifact(f"Study {j+1}",frames[1200],observation=test)
                for j,(_,_,frames,test)in enumerate(stage)]
    traits,rating=consider(model,panel,choices(stage),brief,scope,old)
    distances=np.linalg.norm(np.asarray(traits)-np.mean(traits,axis=0),axis=-1)
    novelty=distances/max(.0001,distances.max())
    priorities=np.array(rating["estimate"])+controls["innovation"]*.11*novelty
    preferred=[int(i)for i in np.argsort(-priorities)if stage[i][3]["within_bounds"]][:2]
    parents=preferred or [int(np.argmax(priorities))]
    more=[]
    attempts=0
    while len(more)<count and attempts<4*count:
        p=constraints.restrict(plans[parents[len(more)%len(parents)]].vary(rng,controls["exploration"]))
        if p not in set(more+plans):
            more.append(p)
        attempts+=1
    if more:
        stage.extend(render(page,more))
    used=set()
    distinct=[]
    for row in stage:
        signature=digest(row[2][1200])
        if signature not in used:
            distinct.append(row)
            used.add(signature)
    from .direction import Taste
    reviewer=Taste()
    alternatives=choices(distinct)
    require(len(alternatives)>=2,"Too few distinct designs")
    axes=reviewer.observe([v.raw for v in alternatives],brief)
    critique=dict(model=reviewer.identity,predictions=axes,scope="experimental group predictions",
                  decision_weight=0,reason="No established benefit over the visual prior")
    origin=dict(generation="local typographic, layout, palette and geometric variations",
                starting=rating["estimate"],novelty=novelty.tolist(),first_round=count,
                conditioning=asdict(constraints),context=context,
                parents=parents,seed=seed,control=controls,viewport="desktop reaction and both widths checked")
    rendered={}
    for i,(_,markup,pixels,_) in enumerate(distinct):
        prefix=f"studies/{i+1}"
        rendered[prefix+".html"]=markup
        for w,raw in pixels.items():
            rendered[prefix+f"-{w}.png"]=raw
    outcome=compare(history,project,"visual",brief,alternatives,person=person,direction=direction,
                    panel=panel,mind=model,sources=origin,rendered=rendered,critique=critique)
    outcome.brief["exploration"]=origin
    outcome.times.update(review=outcome.times["total"],total=round((time.monotonic()-start)*1000,3))
    return outcome
