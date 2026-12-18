"""Explore a small visual design space. Styles are programs, measurements are outcomes.

The supplied grammar controls the layout and drawing family. A learned panel
sees actual viewport pixels. It has no access to the browser's technical verdict
during fitting. No claim is made that the highest-scoring sketch is beautiful.
"""
from __future__ import annotations

from dataclasses import dataclass,asdict
import colorsys
import html
import math
from pathlib import Path
import random
import subprocess
import tempfile

import numpy as np

from .agency import Character
from .paths import HOME,STATE,key,read,sha,require,digest,canonical
from .taste import Panel
from .review import Artifact,compare,consider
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

    @classmethod
    def initial(cls,rng):
        return cls(rng.randrange(360),rng.randint(65,185),bool(rng.getrandbits(1)),bool(rng.getrandbits(1)),
                   rng.randint(39,58),rng.randint(76,132),bool(rng.getrandbits(1)),rng.randint(0,2),
                   rng.randint(22,72),rng.randint(14,86),rng.randint(12,40))

    def vary(self,rng,explore):
        genes=asdict(self)
        other=asdict(self.initial(rng))
        for k in rng.sample(list(genes),2+round(explore*4)):
            genes[k]=other[k]
        return Design(**genes)


def color(h,l,s):
    r,g,b=colorsys.hls_to_rgb(h%360/360,l,s)
    return "#"+"".join(f"{round(255*c):02x}"for c in (r,g,b))


def print_page(page,d):
    h=d.hue
    bg=color(h,.11 if d.dark else .954,.21)
    fg=color(h,.93 if d.dark else .11,.30)
    sea=color(h,.71 if d.dark else .31,.52)
    sun=color(h+d.shift,.56,.81)
    sand=color(h,.22 if d.dark else .88,.30)
    font="Georgia,serif" if d.serif else "Arial,sans-serif"
    waves=[]
    for i in range(d.lines):
        base=i*405/d.lines
        points=[]
        for x in range(-10,631,5):
            phase=x/d.period+i*.09
            amp=d.height*(.4+.6*i/d.lines)
            y=300+base+amp*math.sin(phase*.55)
            if d.wave==1:
                y+=amp*.72*math.sin(x/90)
            if d.wave==2:
                y+=amp*math.cos(x*.023+i*.21)
            points.append(f"{x},{y:.1f}")
        waves.append('<polyline points="'+" ".join(points)+'"/>')
    words=[html.escape(v)for v in asdict(page).values()]
    brand,title,copy,issue=words
    title_at="2" if d.reverse else "1"
    pic_at="1" if d.reverse else "2"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{brand} · {title}</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0 auto;padding:0 6vw;max-width:1600px;background:{bg};color:{fg};font:17px/1.5 Arial,sans-serif}}
header,footer{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;padding:24px 0}}
header{{border-bottom:1px solid}} footer{{border-top:1px solid;font-size:13px}}
header b{{font-size:28px;letter-spacing:-.05em}}
small{{font:13px Consolas,monospace;text-transform:uppercase;letter-spacing:.08em}}
main{{display:grid;grid-template-columns:{d.columns}fr {100-d.columns}fr;gap:5vw;align-items:center;margin:5vh 0}}
article{{grid-column:{title_at};grid-row:1;min-width:0}}
h1{{font:{"normal" if d.serif else "bold"} clamp(60px,{d.size/12:.2f}vw,{d.size}px)/.95 {font};letter-spacing:-.064em;margin:.27em 0;overflow-wrap:normal}}
p{{max-width:28em;margin:28px 0 0;font-size:clamp(17px,1.52vw,22px);line-height:1.55}}
figure{{margin:0;grid-column:{pic_at};grid-row:1}}
svg{{display:block;width:100%;height:auto;max-height:66vh}}
@media(max-width:740px){{header{{padding:17px 0}} main{{display:flex;flex-direction:column;align-items:stretch;gap:30px;margin:32px 0}}h1{{font-size:clamp(42px,{d.size/8:.2f}vw,72px);line-height:1}}p{{margin:19px 0 0}}figure{{order:{"-1"if d.reverse else "1"}}}svg{{max-height:42vh}}}}
</style></head>
<body><header data-box="bar"><b data-copy>{brand}</b><small data-copy>{issue}</small></header>
<main><article><h1 data-box="title" data-copy>{title}</h1><p data-box="note" data-copy>{copy}</p></article>
<figure data-box="art"><svg viewBox="0 0 620 640" role="img" aria-label="Abstract study of light on water">
<rect width="620" height="640" fill="{sand}"/><circle cx="{250+d.period*2}" cy="{208+d.height//2}" r="{90+d.period}" fill="{sun}"/>
<g fill="none" stroke="{sea}" stroke-width="{max(2,255//d.lines)}">{"".join(waves)}</g>
</svg></figure></main>
<footer data-box="footer"><small data-copy>{brand}</small><span data-copy>01 / 01</span></footer></body></html>"""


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
                    and facts["heading"]==page.headline and len(facts["contrast"])>=3
                    and min(facts["contrast"])>=4.5)
                passall=passall and valid
            require(set(frames)=={375,1200},"Incomplete screen sizes")
            test.update(within_bounds=passall,design=asdict(p),
                        check="two widths, heading, named boxes and solid text contrast")
            yield p,markup,frames,test


def design(history,project="Lowwater",brief="Consider two contrasting cover directions.",
           page=Page(),person="owner",*,count=5,direction=None,seed=217,mind=None):
    """Make alternatives, render, learn which ones to revisit and compare the actual results."""
    require(2<=count<=12,"Sketch budget")
    model=mind or Mind()
    panel=Panel.from_model("visual")
    scope=key([project,person,"visual"])
    old=history.recall(project,"preferences",{}).get(scope)
    c=Character(history.recall(project,"signals"))
    controls=c.control()
    rng=random.Random(seed)
    plans=[Design.initial(rng) for _ in range(count)]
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
        p=plans[parents[len(more)%len(parents)]].vary(rng,controls["exploration"])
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
    origin=dict(generation="bounded layout, palette, typography and curve variations",
                starting=rating["estimate"],novelty=novelty.tolist(),first_round=count,
                parents=parents,seed=seed,control=controls,viewport="desktop reaction and both widths checked")
    outcome=compare(history,project,"visual",brief,choices(distinct),person=person,direction=direction,
                    panel=panel,mind=model,sources=origin)
    outcome.brief["exploration"]=origin
    selection=outcome.brief["decision"]["selected"]
    for i,(_,markup,pixels,_) in enumerate(distinct):
        prefix=f"studies/{i+1}"
        outcome.files[prefix+".html"]=markup
        for w,raw in pixels.items():
            outcome.files[prefix+f"-{w}.png"]=raw
        if i==selection:
            outcome.files["selected.html"]=markup
    outcome.brief["artifacts"]={p:digest(raw) for p,raw in outcome.files.items()}
    return outcome
