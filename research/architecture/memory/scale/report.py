from bench import *
data=json.loads((D/'numbers.json').read_text())
assert len(data)==15
labels=['Original','Indexed full','Compressed full','Every 32','Every 128']
names={'flask':'Flask · 100 revisions','s1':'1,000 paths · 256 events','s5':'5,000 paths · 512 events'}
def rows(k):
    group=[r for r in data if r['kind']==k]
    assert [r['mode'] for r in group]==list(modes)
    assert len({r['build']['head'] for r in group})==1
    assert all(r['build']['count']==r['read']['validated'] and r['build']['bytes']==r['read']['bytes'] for r in group)
    return group
M=1024**2
def assess(k):
    group=rows(k)
    a=group[0]
    for label,r in zip(labels,group):
        b=r['build'];s=r['read']
        saving=1-b['bytes']/a['build']['bytes']
        ok=saving>=.70 and s['open']<=a['read']['open'] and s['cold'][1]<50
        print(k,label, 'MiB / reduction / peak build MiB / open / lookup p95 / warm p95 / whole p95 / update p95 / broad p95 / pass',
              *(round(v,3) for v in [b['bytes']/M,100*saving,b['peak']/M,s['open'],s['cold'][1],s['warm'][1],s['whole'][1],b['local'][1],b['wide'][1] if b['wide'] else -1]),ok if k=='s5' else '-')
for k in names:assess(k)
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Forma · Project memory measurements</title><style>
body{background:#f0f3ef;color:#173737;font:16px/1.5 system-ui;margin:auto;max-width:1120px;padding:4vw}
h1{font-size:clamp(28px,4vw,50px);letter-spacing:-.04em;margin:8px 0}section{border-radius:16px;background:white;padding:22px;margin-top:18px;overflow:auto}h2{margin-top:0;font-size:21px}
small{color:#246254;letter-spacing:.1em}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:10px 6px;border-bottom:1px solid #dfe6e2;font-size:14px;white-space:nowrap}th:first-child,td:first-child{text-align:left}td:nth-child(2){min-width:100px}i{display:block;height:7px;background:#1f8473;border-radius:4px}p{max-width:84ch}a{color:#17665a}summary{cursor:pointer;font-weight:650}details{margin-top:20px}
</style><small>FORMA / PROJECT MEMORY / 13 DECEMBER 2026</small><h1>How much history should stay in memory?</h1>
<p>Compare the original store with an index that can look up a single value without opening a full snapshot. Checkpoint intervals change the cost of restoring an entire project. They do not change the stored evidence.</p>
<p>Storage and peak build memory in MiB. All times in milliseconds. Lookup p95 uses 100 historical keys with the map cache cleared and the change index resident. One fresh process per open, with OS caching allowed.</p>"""
for kind in ['flask','s1','s5']:
    group=rows(kind)
    html+='<section><small>'+('REAL REPOSITORY' if kind=='flask' else 'GENERATED REFERENCE MAPS')+'</small><h2>'+names[kind]+'</h2>'
    html+='<table><tr><th>Layout</th><th>Disk</th><th>Peak build</th><th>Open</th><th>Lookup p95</th><th>Local write p95</th><th>Whole map p95</th></tr>'
    for label,r in zip(labels,group):
        b,s=r['build'],r['read']
        html+=f"""<tr><td>{label}</td><td>{b['bytes']/M:.2f}<i style="width:{100*b['bytes']/group[0]['build']['bytes']:.3f}%"></i></td><td>{b['peak']/M:.1f}</td><td>{s['open']:.2f}</td><td>{s['cold'][1]:.3f}</td><td>{b['local'][1]:.3f}</td><td>{s['whole'][1]:.2f}</td></tr>"""
    html+='</table><details><summary>Median / p95 / maximum in ms</summary><table><tr><th>Layout</th><th>Map cache empty</th><th>Warm key</th><th>Whole map</th><th>Local write</th><th>Broad write</th></tr>'
    for label,r in zip(labels,group):
        b,s=r['build'],r['read']
        html+='<tr><td>'+label+'</td>'+''.join('<td>'+(' / '.join(f'{v:.3f}' for v in x) or 'No sample')+'</td>' for x in [s['cold'],s['warm'],s['whole'],b['local'],b['wide']])+'</tr>'
    html+='</table></details></section>'
html+='<p>Full map retrieval has only ten samples per layout. Broad writes change over 20 entries. Use these as development measurements and inspect worst cases before choosing a layout.</p><a href="README.md">Decision and limits</a> · <a href="numbers.json">Raw data</a> · <a href="stress.txt">Failure tests</a></html>'
(D/'report.html').write_text(html,encoding='utf8')
