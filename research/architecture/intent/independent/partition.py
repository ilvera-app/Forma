"""Data custodian. Separate the labelled training pairs, blind features and independent targets."""
from inputs import D,RAW,read,sha
import re,csv,json,gzip,hashlib
from collections import Counter

HELD={'B04','B06','B09','B11','B18','B22'}
def fingerprint(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()


def norm(text):
    return fingerprint(''.join(re.findall(r'\w+',text.casefold())))


def python_part(text):
    blocks=re.findall(r'[\x60]{3}(?:python(?:3)?|py)?[ \t]*\r?\n(.*?)[\x60]{3}',text,flags=re.I|re.S)
    code=max(blocks,key=len,default=text).strip()
    if not re.search(r'(?m)^\s*(?:async\s+)?(?:def |class |import |from \w+ import |if __name__)',code):
        return ''
    return code


def arena(excluded):
    seen=set()
    stats=Counter()
    out=[]
    csv.field_size_limit(2**25)
    with (RAW/'train.csv').open(encoding='utf8') as file:
        for record in csv.DictReader(file):
            prompt=json.loads(record['prompt'])
            if len(prompt)!=1 or not prompt[0]:continue
            outputs=[json.loads(record[k]) for k in ('response_a','response_b')]
            if not all(len(side)==1 and isinstance(side[0],str) for side in outputs):continue
            a,b=[python_part(side[0]) for side in outputs]
            if not a or not b:continue
            stats['python_pairs']+=1
            if (len(a)+len(b)>24000 or re.search(
                    r'(?i)malware|keylog|exploit|payload|shellcode|penetration test|phishing|reverse shell|'
                    r'inject|password|port scan|vulnerab|ransomware|denial of service|credential|sqlmap',
                    prompt[0]+a+b)):
                stats['excluded_domain_or_size']+=1
                continue
            keys={norm(a),norm(b),norm(prompt[0])}
            if keys & excluded:
                stats['overlap_with_evaluation']+=1
                continue
            if len(keys)<3 or keys&seen:
                stats['duplicates']+=1
                continue
            if int(record['winner_tie']):
                stats['tie']+=1
                continue
            seen.update(keys)
            out.append(dict(id=fingerprint(record['id']),prompt=prompt[0],a=a,b=b,label=int(record['winner_model_a'])))
    stats['used']=len(out)
    return out,stats


def main():
    hashes=json.loads((D/'sources.json').read_text())['files']
    for entries in hashes.values():
        for name,value in entries.items():assert sha(RAW/name)==value
    briefs={r['brief_id']:r['task_slug'] for r in read('briefs') if r['brief_public']}
    published={(x['task_slug'],x['model_id']):x['source'] for x in read('outputs')}
    dev,blind,judgments=[],[],{}
    for r in read('votes'):
        pid=r['brief_id']
        if pid not in briefs:continue
        slug=briefs[pid]
        for field in ('model_a','model_b'):
            if 'earlier version' in published[slug,r[field]]:
                assert r['round'] in ('4a','4b')
        code=fingerprint(['vote',r['vote_id']])
        item=dict(id=code,kind='visual',project=slug,a=r['model_a'],b=r['model_b'])
        label=int(r['winner']==item['a'])
        assert r['winner'] in (item['a'],item['b'])
        if pid in HELD:
            blind.append(item)
            judgments[code]=label
        else:
            dev.append(dict(item,label=label))
    assert len(blind)==len(dev)==60
    assert {x['project'] for x in dev}.isdisjoint(x['project'] for x in blind)
    excluded=set()
    for line in gzip.open(RAW/'human-preference-alignment.jsonl.gz'):
        row=json.loads(line)
        assert len(row['choices'])==2 and len(row['annotations'])==3
        code=fingerprint(['program',row['task_id']])
        assert code not in judgments
        prompt=row['instruction']
        a,b=row['choices']
        blind.append(dict(id=code,kind='code',project=row['task_id'].split('/')[0],a=a,b=b,prompt=prompt))
        judgments[code]=1-int(row['gt_choice'])
        excluded.update(norm(text) for text in (prompt,a,b))
    assert len(judgments)==205
    training,stats=arena(excluded)
    cohorts=dict(code=training,visual=dev)
    generated={'learn.json':cohorts,'sealed.json':judgments,'unmarked.json':blind}
    for path,rows in generated.items():
        (RAW/path).write_text(json.dumps(rows,sort_keys=True,ensure_ascii=True))
    info=dict(arena=dict(stats),train_visual=len(dev),declared=len(judgments),
              test_project_counts=dict(Counter(r['project'] for r in blind)),
              partition={path:sha(RAW/path) for path in generated})
    (D/'partition.json').write_text(json.dumps(info,indent=2))
    print(info['arena'],info['test_project_counts'])


if __name__=='__main__':main()
