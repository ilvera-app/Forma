"""One unchanged reader, no training or inference access to labels or later turns."""
from corpus import D, rows, digest
import sys,json
sys.path.insert(0,str(D.parent/'relations'))
from relations import Encoder, read, words, support

def main():
    for line in (D/'inputs.sha256').read_text().splitlines():
        sha,name=line.split()
        assert digest(D/name)==sha,name
    enc=Encoder()
    bank=support(enc)
    report={}
    for full in [False,True]:
        inputs={}
        for v,(task,r,e,a) in rows():
            text=v['message']+(' '+v['observation'] if full else '')
            inputs[(v['item'],text)]=[task] if r else []
        samples=[([item],0,text,None) for item,text in inputs]
        vectors=enc.embed([words(s[2]) for s in samples])
        predictions=read(samples,vectors,bank,1)
        records=[]
        for (item,text),gold,pred in zip(inputs,inputs.values(),predictions,strict=True):
            proposed=sorted({('!' if sign==2 else '')+task for _,task,sign,*_ in pred})
            records.append(dict(item=item,text=text,expected=gold,proposed=proposed))
        n=len(records)
        assert n==(32 if full else 16)
        stats=dict(n=n,exact=sum(x['expected']==x['proposed'] for x in records),
                   invented=sum(not x['expected'] and any(t[0]!='!' for t in x['proposed']) for x in records),
                   missed=sum(bool(x['expected']) and not any(t[0]!='!' for t in x['proposed']) for x in records),
                   correct_requested=sum(bool(x['expected']) and x['expected']==x['proposed'] for x in records))
        print(stats)
        report['combined' if full else 'message']=dict(stats=stats,cases=records)
    single=report['message']['cases']
    both=report['combined']['cases']
    assert all(x['text'].startswith(single[i//2]['text']+' ') for i,x in enumerate(both))
    report['changes']=sum(x['proposed']!=single[i//2]['proposed'] for i,x in enumerate(both))
    print('changed',report['changes'])
    (D/'baseline.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
