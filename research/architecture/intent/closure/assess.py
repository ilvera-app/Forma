"""Recount decisions from the live database and compare with declared gates. No inference."""
from decision import *
from collections import Counter
import csv,tempfile,shutil
from checks import audit_taste,audit_adversarial

def review():
    if not __debug__:raise RuntimeError('checks require assertions')
    audit_taste()
    audit_adversarial()
    for line in (D/'frozen.txt').read_text().splitlines():
        sha,name=line.split()
        assert digest((D/name).read_bytes())==sha
    report=load(D/'integrated.json')
    known=load(D/'results.json')
    prior=load(D/'regressions.json')
    actual=load(D/'witness-results.json')
    project=load(M/'handoff.json')
    for group in ('receipts','links'):
        assert load(D/(group+'-compact.json'))==load(D/(group+'-live.json'))
    rows=[]
    with tempfile.TemporaryDirectory() as work:
        db=Path(work)/'inspect'
        shutil.copyfile(D/'integrated.sqlite',db)
        m=Checkpoints(db)
        h=m.head()
        assert h==report['head']
        while h!=project['snapshot']:
            row=m.get(h,'intent4/state')
            assert row['permission'] is None and row['revision']==project['snapshot']
            assert row['hard']==initial(project)['hard']
            assert row['project_pending']==project['pending']
            rows.append(row)
            h=m.get(h,'intent4/previous')
            assert len(rows)<=report['records']
        assert read(m,h)==project
        m.close()
    rows.reverse()
    assert [r['version'] for r in rows]==list(range(1,report['records']+1))
    phases=Counter(r['phase'] for r in rows)
    decisions=[r for r in rows if r['phase']=='proposal']
    assert len(decisions)==552
    receipt={}
    for i,(name,file) in enumerate([('git',I/'goals/questions.txt'),('publication',I/'repair/questions.txt'),('archive',I/'repair/archive2.txt')]):
        c=Counter(exact=0,ambiguous=0,correct=0,false=0,possible=0)
        windows={'personal':{0,2},'timed':{0},'shared':{0,1,2},'clarify':set()}
        for entry,line in zip(decisions[80*i:80*(i+1)],file.read_text(encoding='utf8').splitlines(),strict=True):
            y,q=line.split('|',1)
            assert q==entry['details']['message']
            label,=entry['interpretations']
            c['exact' if y!='clarify' else 'ambiguous']+=int(y==label)
            c['correct']+=len(windows[label]&windows[y])
            c['possible']+=len(windows[y])
            c['false']+=len(windows[label]-windows[y])
        assert c==known['receipts'][name]
        receipt[name]=dict(c,meets_numbers=c['exact']>=54 and c['ambiguous']==20 and c['false']==0 and c['correct']>=108)
    labels=[set(x['gold']) for x in load(I/'relations/bridge.json')['examples']]
    for name,task,*_ in load(I/'check/situations.json'):labels.extend([set(),{'0'+task}])
    for file in ('challenge.txt','clauses2.txt','link_cases.txt'):
        labels.extend(set(line.split('|')[-2].split()) for line in (I/'repair'/file).read_text().splitlines())
    lost=[]
    for entry,g in zip(decisions[240:],labels,strict=True):
        got=set(entry['interpretations'])
        for restriction in sorted(g-got):
            if '!' in restriction:
                lost.append(dict(text=entry['details']['message'],missing=restriction,
                                 proposed=sorted(got),reversed=restriction.replace('!','') in got))
    episodes=[i for i,r in enumerate(rows) if r['phase']=='brief']
    for i in episodes:
        start,pressure,choice,preview,counter,nextbrief=rows[i:i+6]
        assert [x['phase'] for x in rows[i:i+6]]==['brief','pressure','operator choice','preview','counterevidence','brief change']
        assert pressure['advice']==start['advice'] and pressure['observations']==start['observations']
        assert choice['chosen']!=choice['advice']['choice'] and preview['outcomes'][-1]['choice']==choice['chosen']
        assert preview['outcomes'][-1]['artifact']==choice['options'][choice['chosen']]['hash']
        assert counter['advice']['choice']==choice['chosen'] and nextbrief['chosen'] is None
        assert start['preference']['scope']!=nextbrief['preference']['scope']
    assert len(episodes)==len(set(rows[i]['case'] for i in episodes))==24
    signals=actual['retained subset']
    both=signals['retained']
    assert known['signals']['keep']==dict(curiosity=True,doubt=False,satisfaction=True)
    assert both['correct']*10>=11*signals['no curiosity']['correct']
    assert both['calls']*10<=9*signals['no satisfaction']['calls'] and both['correct']>=signals['no satisfaction']['correct']
    probes=[r for r in rows if r['phase']=='probe']
    assert len(probes)==120
    for p,fixture in zip(probes,load(D/'signals.json'),strict=True):
        assert p['source']==fingerprint(fixture)
        assert p['details']['hypothesis'] in (None,fixture['truth'])
        assert p['signals']==known['signals']['keep']
    packet=[]
    for name in ['reader-A.csv','reader-B.csv']:
        with (I/'check'/name).open(encoding='utf8') as f:
            sheet=list(csv.reader(f))[1:]
            packet.append(sum(all(cell.strip() for cell in x[5:12]) for x in sheet))
    assert prior['memory'] and prior['goal_trial']['exact']==72
    # Gate D and independent reviews are separate human dependencies. Never auto-certify provenance.
    blockers=[]
    if not all(v['meets_numbers'] for v in receipt.values()):blockers.append('B: failed receipt transfer')
    if lost:blockers.append('F: lost prohibitions')
    if packet!=[72,72]:blockers.append('Independent intent review not complete')
    blockers.append('D: no independently verified blind choice cohort or frozen taste model in this run')
    budget=report['peak_mib']<512 and max(report['p95_ms'].values())<250
    if not budget or not report['equivalent']:blockers.append('F: replay or cost')
    assert blockers
    result=dict(release=False,permission=None,blocked=blockers,phases=phases,head=report['head'],
                receipt=receipt,missing=lost,reviewed_prefixes=packet,performance=report,signals=signals,
                project=project['project'],parent=project['snapshot'],open_question=project['pending']['next'])
    (D/'assessment.json').write_text(json.dumps(result,indent=2)+'\n')
    print(len(rows),'records checked,',len(lost),'lost vetoes. Chapter 5 release blocked.',blockers)

if __name__=='__main__':review()
