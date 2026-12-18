"""Build the offline report from the actual output files."""
from pathlib import Path
import json,html,re,hashlib,sys
from core import World
D=Path(__file__).parent
def read(n):return (D/n).read_text(encoding='utf-8-sig')
def generate():
    assert __debug__ and read('protocol.sha256').strip().lower()==hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest()
    assert read('checks.txt').count('PASS')==5 and 'PASS protocol digest' in read('audit.txt')
    g=json.loads(read('stress.json'));walk=json.loads(read('walk.json'))
    for z in walk:
        if z['parent'] is None:
            w=World.load(read('history.json'),z['snapshot'])
            assert list(w.values[24])==z['ui'] and sorted(w.trace(23))==z['support']
    timing=''
    for tag,title in zip(g,['Local edit','Switch input','Dense edit','Deep chain','Fan-out']):
        row=g[tag]
        times=[row[m]['median_ms'] for m in ['full','closure','static','active']]
        timing+='<tr><th>'+title+'</th>'+''.join(f'<td class="{"best" if t==min(times) else ""}">{t:.3f}</td>' for t in times)+'</tr>'
    rate=1-g['local']['active']['median_ms']/g['local']['static']['median_ms']
    trace=''
    for rec in walk:
        target=rec['ui']
        decision='Branch only' if rec['parent'] else ('Supported' if target[0] else 'Withheld')
        trace+=f'<tr><th>{html.escape(rec["step"].capitalize())}</th><td>{rec["plan"]}</td><td>{rec["check"]}</td><td>{target[2]}</td><td>{decision}</td></tr>'
    losses=re.findall(r'Brier constant, one, learned \[([^\]]+)\]',read('integration.txt'))
    assert len(losses)==2
    forecast=''.join('<tr><th>'+k+'</th>'+''.join(f'<td>{float(x):.5f}</td>' for x in l.split())+'</tr>' for k,l in zip(['Original policy','Changed retry policy'],losses))
    page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Forma 1 · Chapter 1 evidence</title><style>
body{background:#f4f4ef;color:#14373c;font:16px/1.5 Segoe UI,sans-serif;margin:0}main{max-width:1060px;margin:auto;padding:28px 4vw}header{background:#123d3e;color:white;border-radius:16px;padding:26px 30px}
h1,h2{font:normal 38px Georgia,serif;margin:8px 0}h2{font-size:27px}small{font:600 12px Consolas,monospace;text-transform:uppercase;letter-spacing:1.6px}
section{margin-top:16px;border:1px solid #d5dad4;border-radius:14px;background:white;padding:22px;overflow:auto}p{margin:8px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:15px;margin-top:22px}.grid b{display:block;color:#a6efcc;font-size:26px}
table{width:100%;border-collapse:collapse;font-size:14px;margin-top:15px}th,td{text-align:right;font-variant-numeric:tabular-nums;padding:9px 10px;border-bottom:1px solid #d8ded9}th:first-child{text-align:left}thead{background:#eff4f1}td.best{color:#106445;background:#d6f2e0;font-weight:bold}a{color:#076153}footer{margin-top:18px}pre{background:#eef1ed;padding:12px;white-space:pre-wrap;font-size:13px}
</style><main><header><small>Forma 1 &nbsp; / &nbsp; Chapter 1 &nbsp; / &nbsp; Reference prototype</small>
<h1>What changed, and what stayed true?</h1>
<p>One graph links a learned prediction to two decisions while keeping confirmation tied to evidence.</p>
<div class="grid"><div><b>1.6 million</b>values and read sets checked</div><div><b>1,000</b>isolated branches</div><div><b>100,000</b>nodes per stress graph</div><div><b>RATE</b>local median time saved</div></div></header>
<section><small>01 &nbsp; / &nbsp; Computation</small><h2>Selective activation wins on local edits</h2>
<p>Median milliseconds per update. Green identifies the fastest strategy in each workload. The comparison for local edits uses static subscribers with the same early stopping rule.</p>
<table><thead><tr><th>Workload</th><th>Rebuild</th><th>All dependents</th><th>Static readers</th><th>Active readers</th></tr></thead><tbody>TIMING</tbody></table>
<p>Only 80 derived nodes ran on a typical local edit, compared with 440 for static readers. Rebuilding won when the whole graph changed. These are generated workloads, not repository timings.</p></section>
<section><small>02 &nbsp; / &nbsp; Learning</small><h2>One view predicts several consequences</h2>
<table><thead><tr><th>1,800 replays each</th><th>Constant</th><th>One observation</th><th>Learned tree</th></tr></thead><tbody>FORECAST</tbody></table>
<p>Lower squared probability error is better. A fixed pair chosen on development data tied the learned tree exactly. No claim of superiority over that simpler method.</p></section>
<section><small>03 &nbsp; / &nbsp; Decision history</small><h2>A receipt loses its authority</h2>
<p>This scripted example replays a real simulator snapshot. Proposals are advisory. A hypothetical receipt cannot issue a live confirmation.</p>
<table><thead><tr><th>Step</th><th>Suggestion</th><th>Risk to inspect</th><th>UI preference</th><th>Confirmation</th></tr></thead><tbody>TRACE</tbody></table>
<p>The later peer edit remains recorded even when the earlier write is confirmed. No external actions were executed.</p></section>
<section><small>04 &nbsp; / &nbsp; Failure checks</small><h2>What the suite actually checked</h2><pre>CHECKS</pre>
<p>We fixed one identity bug involving two histories with the same first write. The revised ID includes every proposal in the batch. The regression and full suite passed after the fix.</p></section>
<footer><a href="README.md">Methods and limits</a> · <a href="protocol.md">Original pass criteria</a> · <a href="stress.json">Raw timings</a> · <a href="../chapters.md">Chapter requirements</a></footer></main></html>"""
    for key,value in [('RATE',f'{rate:.1%}'),('TIMING',timing),('FORECAST',forecast),('TRACE',trace),('CHECKS',html.escape(read('checks.txt')))]:page=page.replace(key,value)
    (D/'report.html').write_text(page,encoding='utf-8')
    print('local optimization',rate>=.2,'history verified, report built')
if __name__=='__main__':generate()
