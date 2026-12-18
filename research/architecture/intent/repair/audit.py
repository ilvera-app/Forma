"""Independent arithmetic, reconstructed receipt grades, immutable input checks."""
import sys,json,re,hashlib,tempfile
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
G=D.parent/'goals'
sys.path.insert(0,str(G))
import policy,project
if not __debug__:raise RuntimeError('assertions required')
def read(name):return json.loads((D/name).read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def native():
    result=read('negotiation.json')
    report={}
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        calibration,card,ids=project.create(tmp)
        states=project.read(tmp,ids)
        pairs=[(c,states[ids[i]]) for i,c in enumerate(calibration)]
        mapping=policy.bind(pairs)
        tied=policy.bind([(card0,dict(record,extra=card0['person'])) for card0,record in pairs])
        assert 'person' not in tied and set(mapping)==set(card)
        groups=[[6],[9],[10],[8],[11],[7],[6,12]]
        for k,f in [('git',G/'questions.txt'),('publication language only',D/'questions.txt')]:
            outputs=result['contrast average '+k]
            original=outputs['guesses']
            y=[s.split('|')[0] for s in f.read_text().splitlines()]
            assert Counter(y)==dict.fromkeys(['personal','timed','shared','clarify'],20)
            frozen=[]
            for g in original:
                per=[]
                for seq in groups:
                    records={ids[i]:states[ids[i]] for i in seq}
                    absent={i:{key:v for key,v in row.items() if key!=mapping['person']} for i,row in records.items()}
                    got=policy.decide(g,mapping,card,records)
                    if g in ['personal','timed']:
                        assert not policy.decide(g,tied,card,records)
                        assert not policy.decide(g,mapping,card,absent)
                    per.append(got)
                frozen.append(per)
            # Archive the measured decisions before consulting Git's pretty printer.
            p=D/('review-'+k.split()[0]+'.json')
            p.write_text(json.dumps(frozen))
            before=sha(p)
            official={i:project.native(tmp,oid) for i,oid in ids.items()}
            c=Counter(exact=0,ambiguous=0,possible=0,correct=0,false=0)
            for label,g,links in zip(y,original,json.loads(p.read_text()),strict=True):
                if g==label:c['ambiguous' if g=='clarify' else 'exact']+=1
                for seq,linked in zip(groups,links,strict=True):
                    fields=set(card)
                    if label!='timed':fields.remove('instant')
                    if label=='shared':fields.remove('person')
                    hits=[ids[i] for i in seq if label!='clarify' and all(official[i][f]==card[f] for f in fields)]
                    if len(hits)==1:c['possible']+=1
                    if linked:c['correct' if [linked]==hits else 'false']+=1
            assert sha(p)==before and dict(c)==outputs['counts']
            report[k]=dict(c)
    return report

def check():
    frozen={}
    for path,checksum in re.findall(r'Path : (.+)\nHash : ([A-F0-9]+)',(D/'freeze.txt').read_text(encoding='utf-8-sig')):
        frozen[Path(path).name]=checksum.lower()
    assert len(frozen)==16
    for name,value in frozen.items():assert sha(D/name)==value,name
    for file in (G/'frozen.txt').read_text(encoding='utf-8-sig').splitlines():
        n,s=file.split()
        assert sha(G/n)==s.lower()
    for line in (D.parent/'check/inputs.sha256').read_text().splitlines():
        s,n=line.split()
        assert sha(D.parent/'check'/n)==s
    prior=read('../relations/bridge.json')['examples']
    reg=read('regression.json')
    checksets=[]
    for name,rows,result in [
          ('old',[z['gold'] for z in prior],reg['joint']['old']),
          ('challenge',[s.split('|')[1].split() for s in (D/'challenge.txt').read_text().splitlines()],read('challenge-results.json')['joint'])]:
        c=Counter()
        for a,b in zip(rows,result['proposals'],strict=True):
            c['exact']+=int(set(a)==set(b))
            c['lost']+=sum('!' in edge for edge in set(a)-set(b))
            c['empty']+=int(not a and not b)
        assert all(result['counts'][k]==v for k,v in c.items())
        checksets.append(dict(c))
    orders=[]
    for seed in [683421,197643]:
        records=read(f'orders-{seed}.json')['current and past']
        assert len(records)==103
        assert all(sum(x.values())==400 and x['correct']+x['miss']==80 and not x['wrong'] and x['correct']>0 for x in records)
        orders.extend(x['correct'] for x in records)
    q=read('study-427201.json')
    assert all(sum(z.values())==400 for z in q['scores'].values())
    assert q['scores']['repeat']==dict(correct=32,miss=48,withheld=320)
    report=dict(pinned=len(frozen),native=native(),signed=checksets,orders=len(orders),minimum=min(orders),maximum=max(orders))
    print(report)
    (D/'audit.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':check()
