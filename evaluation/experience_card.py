"""Build a standalone HTML summary from locked scores."""
from forma.paths import *
D=HOME/"results/recurrent-v1"
def card():
    tags=["v1","fresh","alternate","software"]
    data=[read(D/"final"/(k+".json"))["totals"]for k in tags]
    totals=read(D/"final_time/scores.json")["totals"]
    def fmt(a):return f'{a["success"]/a["n"]:.2%}'
    titles=["Original cases","Fresh draws","Alternate rules","NumPy behavior"]
    blocks=""
    for j,g in enumerate(data):
        a,b=g["all"]["frozen"],g["all"]["adaptive"]
        blocks+=f"""<section id="s{j}" {'hidden'if j else ''}><h2>{titles[j]} · {b['n']:,} cases</h2>
        <div class="grid"><article>Previous model<strong>{fmt(a)}</strong>{a['success']} correct</article>
        <article class="main">New candidate<strong>{fmt(b)}</strong>{b['success']} correct</article>
        <article>Choice + exact effect<strong>{b['both']/b['n']:.2%}</strong>{b['both']} correct</article>
        <article>Constraint failures<strong>{b['guard']}</strong>Previously {a['guard']}</article></div>"""
        blocks+='<div class="key"><i></i> Previous model <i class="current"></i> New candidate</div>'
        for k,r in g.items():
            if k=="all":continue
            u,v=r["frozen"],r["adaptive"]
            name=dict(program="Python lists",arithmetic="Arithmetic",spatial="Spatial",sequence="Sequence",intervention="Interventions").get(k,k)
            blocks+=f"""<div class="row"><b>{name}</b><div><div class="bar" style="width:{fmt(u)}"></div>
            <div class="bar current" style="width:{fmt(v)}"></div></div><div>{u['success']} → {v['success']} / {v['n']}</div></div>"""
        blocks+=f"<p>Ordered search alone scored {fmt(g['all']['ordered'])}. Equal weighting scored {fmt(g['all']['uniform'])}. The first memory checkpoint scored {fmt(g['all']['early'])}.</p></section>"
    table=""
    for step in (1,2,4,8):
        v=totals["all"+str(step)]
        table+=f'<tr><td>{step}</td>'+''.join(f'<td>{v[key]/v["n"]:.1%}</td>' for key in ["32_frozen","32_adaptive","128_frozen","128_adaptive"])+'</tr>'
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Forma | Temporal learning</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#142e38;font:16px/1.5 system-ui,sans-serif}
    main{max-width:980px;margin:auto;padding:36px 22px 65px}header{font-weight:750;letter-spacing:.13em;font-size:12px;color:#245e58}
    h1{font-size:clamp(34px,6vw,52px);letter-spacing:-.05em;line-height:1.04;margin:16px 0}
    h2{letter-spacing:-.025em;font-size:23px;margin:24px 0 12px}
    p{max-width:80ch}button{background:white;border:1px solid #d5dad9;border-radius:20px;padding:9px 16px;font:inherit;font-weight:600;cursor:pointer}
    button[aria-pressed=true]{color:white;background:#19394c}nav,.grid,.key{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
    nav{margin-top:24px}.grid article{background:#fff;flex:1;padding:16px;border:1px solid #dfe3dd;border-radius:12px;color:#40556a;font-size:14px;min-width:176px}
    .grid .main{background:#d7f0e2}.main strong{color:#005a49}
    strong{font-size:clamp(20px,4vw,32px);display:block;font-variant-numeric:tabular-nums;color:#123748;letter-spacing:-.04em}
    .key{font-size:13px;margin:22px 0 12px}.row{display:grid;grid-template-columns:125px 1fr 146px;gap:15px;align-items:center;border-top:1px solid #d5dad9;padding:10px 0;font-size:15px}
    .bar,i{background:#8da0b3;border-radius:3px;height:9px;margin:4px 0}i{width:12px}.current{background:#087d70}
    .row div:last-child{text-align:right;font-variant-numeric:tabular-nums}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
    td,th{text-align:center;border-bottom:1px solid #cdd7d4;padding:8px}td:nth-child(3),td:nth-child(5){color:#005a49;font-weight:bold}
    footer{margin-top:22px;padding-top:14px;border-top:1px solid #bac9c4;font-size:14px}
    @media(max-width:550px){.row{grid-template-columns:92px 1fr 100px;font-size:12px;gap:7px}.grid article{min-width:135px;padding:10px}button{font-size:13px;padding:8px}td,th{padding:4px;font-size:12px}}
    @media print{section[hidden]{display:block}nav{display:none}section{break-inside:avoid}}
    </style><main><header>FORMA &nbsp; / &nbsp; RESEARCH &nbsp; · &nbsp; 16 DECEMBER 2026</header>
    <h1>Learning from transitions</h1><p>Choose the one action among eight that satisfies both requirements. Every case supplies 32 demonstrations. Chance is 12.5%. The target is above 75%.</p>
    <nav>"""+''.join(f'<button data-id="s{i}">{s}</button>' for i,s in enumerate(titles))+"</nav>"+blocks+"""
    <h2>How long do predictions stay correct?</h2>
    <p>Separate rollout experiment on 96 simulated environments. No intermediate answer is shown. Each cell reports the fraction of all 3,072 trajectories whose full state was correct at that horizon.</p>
    <table><thead><tr><th>Actions</th><th colspan="2">32 observations</th><th colspan="2">128 observations</th></tr>
    <tr><th></th><th>Previous</th><th>New</th><th>Previous</th><th>New</th></tr></thead><tbody>"""+table+"""
    </tbody></table><footer>These experiments measure finite numerical decisions and simulated behavior. No repository repair or general intelligence claim. Read README.md for assumptions, controls and implementation details.</footer></main>
    <script>function show(id){document.querySelectorAll('section').forEach(s=>s.hidden=s.id!==id);document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===id)))}document.querySelectorAll('button').forEach(b=>b.onclick=()=>show(b.dataset.id));show('s0')</script></html>"""
    atomic(D/"scorecard.html",html.encode())
if __name__=="__main__":card()
