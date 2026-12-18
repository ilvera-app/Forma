"""Check the saved trajectory from disk and render an offline audit."""
from route import *
import html
reload()
out=load('handoff.json')
history=(D/'history.json').read_bytes().decode()
events=out['events']
def event(stage):
    hits=[x for x in events if x['evidence']['stage']==stage]
    assert len(hits)==1
    return hits[0]
assert event('request')['evidence']['adapter']==sha((D/'route.py').read_bytes())
for title,stage,k in [('baseline','request','baseline'),('compatibility','candidate','compatibility'),('revised','applied','suite')]:
    assert sha((D/(title+'.txt')).read_text().encode())==event(stage)['evidence'][k]
def snapshot(stage):return World.load(history,until=event(stage)['revision'])
old=snapshot('candidate').ticket(14)
assert not snapshot('conflict').current(old) and not snapshot('fresh disposable checkout').current(old)
ticket=snapshot('revision 7').ticket(17)
assert snapshot('peer revision 8').current(ticket)
assert not snapshot('missing scope').current(ticket)
assert not snapshot('restored correct evidence').current(ticket)
branches=World.load((D/'imagination.json').read_text())
require_block(branches,17)
assert branches.values[17]
rows=[]
for name,expected,result,filter_only,actual in out['probes']:
    e=event(name)
    answer=events[e['revision']]['evidence']
    assert answer['stage']=='delivered' and answer['check']==name
    assert actual==expected==e['confirm']==(answer['status']==200)
    assert answer['request_id']==out['submission']
    evidence=e['evidence']
    def cell(v):return html.escape(str(v))
    rows.append('<tr><td>'+cell(name)+'</td><td>'+cell(evidence['response'])+'</td><td class="'+('yes' if actual else 'hold')+'">'+cell(answer['body'])+'</td><td><details><summary>Inspect</summary><code>'+cell(evidence['sql'] or 'No receipt read')+'</code><p>'+cell(evidence['file'])+' lines '+cell(evidence['span'])+'</p></details></td></tr>')
assert len(rows)==11
assert sum(e['evidence']['status']==200 for e in events if e['evidence']['stage']=='delivered')==5
print('11 delivered responses, expired tickets, branch isolation, adapter and test output hashes checked')
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Forma · Chapter 2 audit</title><style>body{background:#f0f4f3;color:#183738;font:16px/1.5 system-ui;margin:auto;padding:4vw;max-width:1040px}h1{font-size:clamp(24px,4vw,48px);line-height:1.1}section{background:white;border-radius:16px;padding:18px;margin:15px 0;overflow:auto}table{border-collapse:collapse;text-align:left;width:100%}th,td{padding:10px;border-bottom:1px solid #dee6e5}code{display:block;max-width:250px;overflow-wrap:anywhere;font-size:13px}.yes,a{color:#006d57}.hold{color:#884800}summary{cursor:pointer}small{letter-spacing:.1em}a{margin-right:16px}</style>
<small>FORMA / CHAPTER 2 / 13 DECEMBER 2026</small>
<h1>Can Forma confirm the right save?</h1>
<p><b>Controlled demonstration passed. Real-project qualification remains open.</b> The researcher added the receipt feature and supplied the meaning of the fields.</p>
<section><b>33 events in one history</b><p>Proposed edit → isolated test → lost reply → revision 7 confirmed → peer revision 8 → evidence challenged → rollback → fresh process replay.</p>
<p>The original app passed 24 tests. The proposed change passed 23 under the old contract. Updating the request in one test restored 24 passes. All 22 source files retained their original hashes.</p></section>
<section><h2>What reached the client</h2><p>5 valid confirmations · 6 withheld · 0 false confirmations in these cases. Four invalid cases returned a plausible success before the graph checked them.</p>
<table><thead><tr><th>Case</th><th>Reader</th><th>Delivered</th><th>Evidence</th></tr></thead><tbody>"""+''.join(rows)+"""</tbody></table></section>
<p>Revision 7 was saved. Revision 8 is now the latest. The action grants no permission to overwrite it.</p><a href="README.md">Audit</a><a href="edit.diff">Diff</a><a href="handoff.json">Evidence</a><a href="history.json">History</a></html>"""
(D/'report.html').write_text(page,encoding='utf8')
