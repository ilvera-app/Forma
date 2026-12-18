"""Recount archived predictions without neural inference, check pointer provenance and pinned inputs."""
import hashlib,json,re
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
def read(name):return json.loads((D/name).read_text())
def check():
    if not __debug__:raise RuntimeError('assertions required')
    hashes={}
    for path,sha in re.findall(r'Path : (.+)\nHash : ([A-F0-9]+)',(D/'link.freeze').read_text(encoding='utf-8-sig')):
        hashes[Path(path).name]=sha.lower()
    for name,sha in hashes.items():assert hashlib.sha256((D/name).read_bytes()).hexdigest()==sha,name
    assert len(hashes)>=14
    predictions=read('link_predictions.json')
    assert len(predictions)==372
    cases=[s.split('|') for s in (D/'link_cases.txt').read_text().splitlines()]
    result={}
    for start in [252,312]:
        c=Counter()
        for i,(tag,focus,gold,text) in enumerate(cases[:32]):
            item=predictions[start+i]
            sources=[x for x in item['events'] if x['kind']=='direct']
            refs=[x for x in item['events'] if x['kind']=='reference']
            expected=gold.split()
            signed=lambda e:str(e['entity'])+('!' if e['sign']==2 else '')+e['action']
            index=0 if tag=='single' else i%2
            check_source=[signed(e) for e in sources]==expected[:-1]
            linked=bool(refs) and check_source
            for ref in refs:
                # The address is relative to emitted source events. No gold enters the reader.
                address=0 if tag=='single' else index+1
                linked=linked and ref['address']==address and ref['token']>sources[index]['token']
                linked=linked and signed(dict(ref,action=sources[index]['action']))==expected[-1]
            c[tag]+=int(linked)
        result[str(start)]=dict(c)
    assert result['252']==dict(single=20,choice=12)
    out=read('handoff-predictions.json')
    lines=(D/'dialogue.txt').read_text().splitlines()
    assert len(out)==len(lines)==32
    for i,(p,line) in enumerate(zip(out,lines)):
        _,first,second,gold,source=line.split('|')
        assert set(p['edges'])==set(gold.split()) and p['permission'] is None
        assert bool(p['unresolved'])==(source=='?')
        if source.isdigit():
            tokens=re.findall(r"[\w]+(?:-[\w]+)*|[^\w\s]",first)
            assert p['links'] and all(link['action']==gold.split()[int(source)][1:] and link['token']>=len(tokens)
                and (link['source'] is None or link['source']<len(tokens)) for link in p['links'])
        else:assert not p['links']
    a=read('link_results.json')
    assert not a['new_losses']
    assert read('stable_results.json')['changes']==[]
    result['reviewed_files']=len(hashes)
    result['dialogues']=len(lines)
    print(result)
    (D/'link_audit.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':check()
