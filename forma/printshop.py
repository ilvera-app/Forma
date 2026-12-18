"""A small compositional design language. Strokes and fields are rendered as geometry."""
from __future__ import annotations

from dataclasses import dataclass
import colorsys
import html
import math
import random

from .paths import require

ART=("soundings","crossing","horizon","orbit")
LAYOUT=("spread","cover","stack")
TONES=("light","dark")


@dataclass(frozen=True)
class Direction:
    """Explicit local constraints for a single edition. A reviewer's instruction has first choice."""
    art:str|None=None
    layout:str|None=None
    tone:str|None=None
    serif:bool|None=None

    def restrict(self,genome):
        from dataclasses import replace
        require(self.art in (None,*ART)and self.layout in (None,*LAYOUT)
                and self.tone in (None,*TONES)and self.serif in (None,True,False),"Unsupported direction")
        return replace(genome,art=self.art or genome.art,layout=self.layout or genome.layout,
                dark=genome.dark if not self.tone else self.tone=="dark",
                serif=genome.serif if self.serif is None else self.serif)


def field(h,l,s):
    r,g,b=colorsys.hls_to_rgb(h%360/360,l,s)
    return "#"+"".join(f"{round(255*t):02x}"for t in (r,g,b))


def palette(d):
    h=d.hue
    tint=h+d.shift
    paper=field(h,.102 if d.dark else .954,.21)
    ink=field(h,.951 if d.dark else .119,.34)
    sea=field(h,.31,.61)
    soft=field(h,.73,.45)
    sun=field(tint,.63,.90)
    shadow=field(h,.19,.66)
    return paper,ink,sea,soft,sun,shadow


def letterforms(x,y,scale,fill):
    return f'<g transform="translate({x} {y}) scale({scale})" fill="{fill}"><path d="M-26 7H25L17 16H-15ZM-11 3L0-21V3ZM4 3V-17L15 3Z"/></g>'


def arc(points,*,fill="none",stroke="none",weight=1,opacity=1,loop=False):
    plot=" ".join(f"{x:.2f},{y:.2f}"for x,y in points)
    tag="polygon"if loop else"polyline"
    return f'<{tag} points="{plot}" fill="{fill}" stroke="{stroke}" stroke-width="{weight}" opacity="{opacity}"/>'


def sketch(d):
    paper,ink,sea,soft,sun,shadow=palette(d)
    offwhite="#f8f3dd"
    rng=random.Random(d.period*13+d.height*17+d.hue)
    def dot(x,y,r,fill):
        return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
    def rect(fill):return f'<rect width="760" height="760" fill="{fill}"/>'
    def rule(x,y,r,stroke,width=1):
        return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="none" stroke="{stroke}" stroke-width="{width}"/>'
    def cross(x,y,fg):
        return f'<path d="M{x-9} {y}h18m-9 -9v18" fill="none" stroke="{fg}" stroke-width="1.5"/>'
    begin='<svg viewBox="0 0 760 760" role="img" aria-label="Abstract maritime illustration" xmlns="http://www.w3.org/2000/svg">'
    elements=[begin]
    if d.art=="horizon":
        # A low sun and its reflection, with perspective spacing between the contours.
        sx=240+4*d.period
        sy=240+d.height
        r=127+d.height
        elements+=[rect(soft),dot(sx,sy,r,sun)]
        for i in range(1,9):
            elements.append(rule(sx,sy,r+i*20,offwhite,.72))
        for j in range(3):
            y=(342,382,435)[j]
            mountains=[(-1,770)]
            for x in range(-5,776,5):
                h=(math.sin(x/135+j*5)*39+math.sin(x/48+j*4)*7)*abs(x-390)/390
                mountains.append((x,y+h+math.cos(x/245)*30))
            mountains.append((769,770))
            elements.append(arc(mountains,fill=(sea,shadow,sea)[j],loop=True))
        elements.append(letterforms(158+d.period,421,1.3,offwhite))
        for i in range(1,d.lines+16):
            p=i/(d.lines+16)
            y=442+332*p**1.45
            wave=[(x,y+(3+p*8)*math.sin(x/(23+d.period*.5)+1.2*i)+p*3*math.sin(x/11))
                  for x in range(-12,788,6)]
            elements.append(arc(wave,stroke=soft,weight=.8+3*p,opacity=.85))
            offset=rng.uniform(-1,1)*74*p
            width=(.1+rng.random())*(.5+p)*94
            elements.append(arc([(sx+offset-width,y),(sx+offset+width,y)],stroke=sun,weight=1+p*10))
    elif d.art=="crossing":
        elements.append(rect(soft))
        for i in range(40):
            y=i*20
            elements.append(arc([(x,y+3*math.sin(x/39+i*.8))for x in range(-4,775,12)],stroke=sea,opacity=.34))
        for side in (-1,1):
            delta=0 if side==-1 else 760
            for j in range(10):
                margin=(10-j)*13
                coast=[(delta,0)]
                for y in range(-10,780,5):
                    w=155+56*math.sin(y/143+side)+46*math.cos(y/79)+29*math.sin(y/(25+d.wave*8))
                    coast.append((delta-side*(w+margin),y))
                coast.append((delta,780))
                elements.append(arc(coast,stroke=offwhite if j<9 else "none",fill=shadow if j==9 else"none",
                                    opacity=.72 if j<9 else 1,loop=True))
        elements+=[f'<path d="M 75 604 C 456 633 298 168 678 152" stroke="{sun}" stroke-width="13" fill="none"/>',
                   f'<path d="M 75 604 C 456 633 298 168 678 152" stroke="{shadow}" stroke-width="3" stroke-dasharray="4 19" fill="none"/>']
        for x,y in [(79,604),(683,152)]:
            elements.extend([dot(x,y,24,sun),dot(x,y,12,shadow),rule(x,y,40,sun,2)])
        elements+=[dot(380,365,45,shadow),letterforms(380,365,1.3,offwhite)]
        for x,y in ((320,139),(461,636),(610,357),(133,389)):elements.append(cross(x,y,offwhite))
    elif d.art=="orbit":
        elements+=[rect(shadow),dot(380,380,302,sea)]
        for r in range(85,340,26):elements.append(rule(380,380,r,soft,.95))
        for j in range(0,360,3):
            a=math.radians(j)
            s,c=math.sin(a),math.cos(a)
            q=350 if j%15==0 else 341
            elements.append(arc([(380+333*c,380+333*s),(380+q*c,380+q*s)],stroke=offwhite,weight=1.5))
        elements+=[dot(380,380,142,sun),dot(363+d.wave*39,334,122,shadow)]
        for j in range(8):
            a=math.pi*(j/4+d.period/120)
            x,y=round(380+250*math.cos(a)),round(380+250*math.sin(a))
            elements.append(dot(x,y,32,offwhite if j%4 else sun))
            if j:elements.append(dot(x+32-j*8,y,26,sea))
        elements.append(cross(380,380,offwhite))
    else:
        elements.append(rect(sea))
        # Uneven radial contours around two islands.
        for center_x,center_y,theta in ((150,230,-.55),(590,555,.86)):
            for layer in range(23,0,-1):
                scale=50+layer*11.
                points=[]
                for i in range(121):
                    a=i*math.pi/60
                    delta=(math.cos(a*2+theta+layer*.022)*.15+math.sin(3*a+theta)*.09+
                           math.sin(a*7+d.height*.04)*.044+math.cos(10*a+theta)*.022)
                    r=scale*(1+delta)
                    points.append((center_x+r*math.cos(a),center_y+r*math.sin(a)*.95))
                fill=(shadow if layer<=13 else sea)if layer in (1,13)else"none"
                elements.append(arc(points,stroke=soft if layer>13 else offwhite,
                                    weight=1+(layer%5==0)*1.6,opacity=.80,fill=fill,loop=True))
            elements.extend([dot(center_x,center_y,15,sun),cross(center_x,center_y,shadow)])
        elements.append(f'<path d="M150 230 Q 325 244 350 386 T590 555" fill="none" stroke="{sun}" stroke-width="3" stroke-dasharray="7 9"/>')
        elements.append(letterforms(348,387,1.4,offwhite))
    elements.append("</svg>")
    return "".join(elements)


def page(source,d):
    brand,title,copy,issue=map(html.escape,(source.brand,source.headline,source.copy,source.issue))
    bg,fg,sea,soft,sun,shadow=palette(d)
    art=sketch(d)
    font='"Baskerville","Palatino Linotype",Georgia,serif'if d.serif else '"Segoe UI",Arial,sans-serif'
    accent=soft if d.dark else sea
    main='minmax(0,1fr)'
    prose,frame="1","2"
    if d.layout!="stack":
        right=100-d.columns
        main=f"minmax(0,{d.columns}fr) minmax(0,{right}fr)"
        if d.reverse:prose,frame="2","1"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{brand} · {title}</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:{bg};color:{fg};font:17px/1.49 "Segoe UI",Arial,sans-serif}}
.shell{{width:min(90vw,1580px);margin:auto}}header,footer,.index,h1,p,figure{{margin:0}}
header,footer{{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}}
header{{border-bottom:1px solid;padding:20px 0}}.flag{{display:flex;gap:11px;align-items:center;
font:600 27px/1.12 "Segoe UI",sans-serif;letter-spacing:-.055em}}
header svg{{width:35px;height:35px}}.number,small{{text-transform:uppercase;
font:12px/1.45 Consolas,monospace;letter-spacing:.11em}}
main{{margin:clamp(28px,5vh,80px) 0;display:grid;grid-template-columns:{main};align-items:center;gap:4.7vw}}
article{{grid-area:1 / {prose};min-width:0}}figure{{grid-area:1 / {frame};position:relative;overflow:hidden}}
figure svg{{display:block;width:100%;height:auto}}.cover figure{{border-radius:49% 49% 0 0}}
.number{{display:inline-flex;align-items:center;gap:14px}}
.number:before{{display:block;content:"";width:48px;height:2px;background:{accent}}}
h1{{font-family:{font};font-weight:{"400" if d.serif else "680"};letter-spacing:{"-.028em" if d.serif else "-.045em"};line-height:1.02;
font-size:clamp(48px,{d.size/12:.2f}vw,{d.size*1.12:.0f}px);text-wrap:balance;overflow-wrap:anywhere;margin:.32em 0}}
p{{font-size:clamp(17px,1.56vw,22px);max-width:30em;line-height:1.55}}
footer{{padding:17px 0 24px;border-top:1px solid}}
.stack main{{gap:44px}}.stack article{{display:grid;grid-template-columns:1.5fr 1fr;gap:12px 6vw;align-items:end}}
.stack h1{{margin:0;font-size:clamp(50px,{d.size/12:.2f}vw,130px)}}
.stack .number{{grid-column:span 2}} .stack figure{{grid-area:2/1;aspect-ratio:3.3/1}}
.stack figure svg{{position:absolute;top:50%;transform:translateY(-50%)}}
@media(max-width:740px){{
.shell{{width:88vw}}header{{padding:15px 0}}.flag{{font-size:23px}}header svg{{width:30px}}
main,.stack main{{display:flex;flex-direction:column;align-items:stretch;gap:29px;margin:32px 0}}
.stack article{{display:block}}h1,.stack h1{{font-size:clamp(44px,{d.size/7:.1f}vw,72px);margin:.35em 0}}
.stack figure{{aspect-ratio:1.16/1}}small,.number{{font-size:11px}}
}}
</style></head>
<body class="{d.layout}"><div class="shell">
<header data-box="masthead"><div class="flag" data-copy>
<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="20" fill="{accent}"/>
<path stroke="{bg}" stroke-width="2.8" fill="none" d="M7 23 Q13 18 20 23 T33 23 M9 28 Q13 24 20 28 T31 28"/>
<path fill="{bg}" d="M10 17 A10 10 0 1 1 30 17Z"/></svg>{brand}</div><small data-copy>{issue}</small></header>
<main><article><span data-copy data-box="label" class="number">Field notes</span>
<h1 data-copy data-box="title">{title}</h1><p data-box="note" data-copy>{copy}</p></article>
<figure data-box="plate">{art}</figure></main>
<footer data-box="foot"><small data-copy>{brand}</small><small data-copy>01 / 01</small></footer>
</div></body></html>"""
