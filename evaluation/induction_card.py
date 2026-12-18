"""Standalone comparison of shared task scores and multi-step behavior."""
from forma.paths import *
D=HOME/"results/induction-v1"

def build():
    tests={s:read(D/f"revision/{s}.json")["totals"]for s in ["v1","fresh","alternate","software"]}
    roll=read(D/"horizon/scores.json")["totals"]
    choices=read(D/"horizon/choices/scores.json")["totals"]
    first=tests["v1"]["all"]["decision"]
    content=""
    fmt=lambda v:f'{v["success"]/v["n"]:.2%}'
    titles=["Original cases","Fresh draws","Alternate rules","NumPy operations"]
    for i,totals in enumerate(tests.values()):
        rows=totals["all"]
        b=rows["decision"]
        content+=f"""<section id="s{i}" {'hidden'if i else ''}><h2>{titles[i]} · {b['n']:,} cases</h2>
        <div class="grid"><article>Previous candidate<strong>{fmt(rows['previous'])}</strong>{rows['previous']['success']} correct</article>
        <article class="main">Revised model<strong>{fmt(b)}</strong>{b['success']} correct</article>
        <article>Choice + exact effect<strong>{b['both']/b['n']:.2%}</strong>{b['both']} correct</article>
        <article>Constraint failures<strong>{b['guard']}</strong>Previously {rows['previous']['guard']}</article></div>"""
        content+='<div class="key"><i></i> Previous model <i class="current"></i> Revised model</div>'
        for k,r in totals.items():
            if k=="all":continue
            u,v=r["previous"],r["decision"]
            name=dict(program="Python lists",arithmetic="Arithmetic",spatial="Spatial",sequence="Sequence",intervention="Interventions").get(k,k)
            content+=f"""<div class="row"><b>{name}</b><div><div class="bar" style="width:{fmt(u)}"></div>
            <div class="bar current" style="width:{fmt(v)}"></div></div><div>{u['success']} → {v['success']} / {v['n']}</div></div>"""
        content+="<h3>Which part helped?</h3><div class='table'><table><thead><tr><th>Variant</th><th>Correct</th><th>Accuracy</th></tr></thead><tbody>"
        for name,label in [("unrevised","First model on these cases"),("initial","Before new training"),("narrow","Narrow practice"),("state","Effects only"),("decision","Diverse decision training"),("no_algebra","Numerical term removed"),("no_order","Ordering term removed"),("no_graph","Dependency terms removed")]:
            content+=f"<tr><td>{label}</td><td>{rows[name]['success']}</td><td>{fmt(rows[name])}</td></tr>"
        content+="</tbody></table></div></section>"
    table=""
    for h in [1,2,4,8,16,32,64,128]:
        v=roll[f"all/{h}"]
        c=choices[str(h)]
        values=[v['endpoint']['decision']/v['n'],v['path']['decision']/v['n'],v['endpoint']['refresh4']/v['n'],c["hits"]["decision"]/c["eligible"]]
        table+=f'<tr><td>{h}</td>'+''.join(f'<td>{x:.2%}</td>' for x in values)+'</tr>'
    source=(HOME/"results/recurrent-v1/scorecard.html").read_text(encoding="utf-8")
    top=source.split('<h1>')[0].replace('Temporal learning','Induction and long tasks')
    top=top.replace('</style>','th:first-child,td:first-child{text-align:left}.table{overflow:auto}h3{margin-top:24px}.fine{font-size:14px;color:#425a67}</style>')
    gap=961-first["success"]
    verdict=f"{gap} more correct decisions needed to exceed 75%." if gap>0 else "The original task threshold was exceeded."
    body=f"""<h1>Decisions over time</h1><p>{verdict} Each task has 32 demonstrations and eight choices. One choice satisfies both requirements. Chance is 12.5%. The first model scored 74.22% on the original test. The revision extends the search with the same learned weights.</p><nav>"""
    body+=''.join(f'<button data-id="s{i}">{s}</button>' for i,s in enumerate(titles))+"</nav>"+content
    body+="""<h2>What happens over 128 actions?</h2>
    <p class="fine">This diagnostic uses the first model. Its forecasts were locked before the revision. The revision was not tested on this long-run suite.</p>
    <p>Separate simulation on 48 environments. The endpoint can be correct even after earlier errors. The full path requires every state to be right. The refresh column supplies the real state every four actions as a diagnostic.</p>
    <div class="table"><table><thead><tr><th>Actions</th><th>Endpoint</th><th>Full path</th><th>Refresh every 4</th><th>Plan choice</th></tr></thead><tbody>"""+table+"""
    </tbody></table></div><p class="fine">Plan choice tests a different question. Pick one of eight event sequences to reach a concrete target. Only uniquely reachable targets count. It does not contribute to the shared score.</p>
    <footer>Forma research · Read README.md for validation criteria, sample sizes and caveats. This is a local synthetic benchmark. It does not measure general programming ability.</footer></main>
    <script>function show(id){document.querySelectorAll('section').forEach(s=>s.hidden=s.id!==id);document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===id)))}document.querySelectorAll('button').forEach(b=>b.onclick=()=>show(b.dataset.id));show('s0')</script></html>"""
    atomic(D/"scorecard.html",(top+body).encode())
if __name__=="__main__":build()
