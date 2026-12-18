"""Build a self-contained offline scorecard from the saved ledgers."""
from forma.paths import *
D=HOME/"results/relations"
def build():
    first=read(D/"evaluation/v1.json")["totals"]
    other=read(D/"replication/scores.json")["report"]
    luna=read(HOME/"results/luna-v1/scores.json")["stats"]
    domains=["program","arithmetic","spatial","sequence","intervention"]
    labels=["Python lists","Arithmetic","Spatial","Sequence","Intervention"]
    def section(tag,title,rows,den,base,new,guard):
        a,b=rows["all"][base],rows["all"][new]
        pct=lambda v:f"{100*v/den:.2f}%"
        html=f"""<section id="{tag}"><h2>{title}</h2><div class="metrics">
        <article>Correct actions<strong>{pct(b['success'])}</strong>from {pct(a['success'])}</article>
        <article>Choice + exact effect<strong>{pct(b['both'])}</strong>from {pct(a['both'])}</article>
        <article>Constraint failures<strong>{b[guard]} / {den:,}</strong>from {a[guard]} failures</article></div>
        <h3>Correct choices by domain</h3><div class="legend"><i></i> Original Forma <i class="teal"></i> Relational candidate</div>"""
        for d,name in zip(domains,labels):
            orig,current=rows[d][base]["success"],rows[d][new]["success"]
            html+=f"""<div class="row"><b>{name}</b><div><div class="bar" style="width:{orig*500/den}%"></div>
            <div class="bar teal" style="width:{current*500/den}%"></div></div><div>{orig} → {current} / {den//5}</div></div>"""
        if tag=="original":
            html+=f"""<h3>Same cases, text interface</h3><p>GPT-6-Luna scored {luna['correct']}/1,280 (13.28%) in two 640-case requests. The replies repeated the example, and five invalid digits disqualified five blocks. Counting individual digits yields 179/1,280. No tools. No claim about general GPT or coding ability.</p>"""
        else:
            html+=f"""<h3>Release check · {'Passed this suite' if other[tag]['passed'] else 'Failed this suite'}</h3>
            <p>Gain over original, paired 95% interval from {100*other[tag]['ci']['original'][0]:.1f} to {100*other[tag]['ci']['original'][1]:.1f} points. Both suites must pass. Sequence accuracy fell on alternate mechanisms.</p>"""
        return html+"</section>"
    parts=section("original","Original 1,280 cases",first,1280,"base","16","guard_failure")
    for tag,title in [("shared","Fresh cases · same mechanisms"),("alternate","Fresh cases · alternate mechanisms")]:
        parts+=section(tag,title,other[tag]["groups"],1280,"original","relation","guard")
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Forma | Shared reasoning</title><style>
    *{box-sizing:border-box}body{background:#f4f3ef;color:#162738;font:16px/1.5 system-ui,sans-serif;margin:0}
    main{max-width:930px;margin:auto;padding:36px 22px}header{font-weight:bold;letter-spacing:.13em;font-size:12px;color:#32635f}
    h1{font-size:clamp(34px,6vw,52px);letter-spacing:-.05em;line-height:1.04;margin:16px 0}
    h2{letter-spacing:-.025em;font-size:23px;margin:22px 0 12px}h3{margin:25px 0 7px;font-size:17px}
    p{max-width:77ch}button{background:white;border:1px solid #d5dad9;border-radius:20px;padding:10px 18px;font:inherit;font-weight:600;cursor:pointer}
    button[aria-pressed=true]{color:white;background:#19394c}nav,.metrics,.legend{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
    nav{margin-top:24px}.metrics article{background:#fff;flex:1;padding:16px;border:1px solid #e0e1dd;border-radius:12px;color:#40556a;font-size:14px;min-width:170px}
    strong{font-size:clamp(20px,4vw,32px);display:block;font-variant-numeric:tabular-nums;color:#123748;letter-spacing:-.04em}
    .legend{font-size:13px;margin:8px 0 15px}.row{display:grid;grid-template-columns:125px 1fr 146px;gap:15px;align-items:center;border-top:1px solid #d5dad9;padding:10px 0;font-size:15px}
    .bar,i{background:#8da0b3;border-radius:3px;height:9px;margin:4px 0}i{width:12px}.teal{background:#087d70}
    .row div:last-child{text-align:right;font-variant-numeric:tabular-nums}footer{margin-top:22px;padding-top:14px;border-top:1px solid #bac9c4;font-size:14px}
    @media(max-width:550px){.row{grid-template-columns:85px 1fr 100px;font-size:12px;gap:7px}button{font-size:13px;padding:8px 10px}}
    @media print{section[hidden]{display:block}nav{display:none}section{break-inside:avoid}}
    </style><main><header>FORMA &nbsp; / &nbsp; RESEARCH &nbsp; · &nbsp; 16 DEC 2026</header>
    <h1>One model, five domains</h1><p>Each case gives 32 demonstrations. Choose the only action among eight that meets both requirements. Chance is 12.5%. These are synthetic decisions. The full release check remains open.</p>
    <nav><button data-id="original">Original test</button><button data-id="shared">Fresh cases</button>
    <button data-id="alternate">New mechanisms</button></nav>"""+parts+"""
    <footer>Internal research measurement · no repository repairs, language or video tests. The candidate runs separately from the editor. See SHARED.md for methods and limitations.</footer></main>
    <script>function show(id){document.querySelectorAll('section').forEach(s=>s.hidden=s.id!==id);document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===id)))}document.querySelectorAll('button').forEach(b=>b.onclick=()=>show(b.dataset.id));show('original')</script></html>"""
    atomic(D/"scorecard.html",html.encode())
if __name__=="__main__":build()
