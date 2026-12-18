"""Data custodian. Seal the connected brief partition before any use of grades."""
from read_release import *
from PIL import Image
import numpy as np
from scipy.spatial.distance import pdist,squareform
import unicodedata,itertools

def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def canonical(s):
    return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',s).casefold()))
def intent(s):
    return canonical(re.split(r'\n\s*(?:[^\w\n]{0,3})?(?:Aesthetics|Description)\s*:',s,flags=re.I)[0])

def inspect():
    paths=load(RAW/'images.json')
    assets={x['asset_id']:x for x in table('assets.parquet')}
    src={s['prompt_id']:s for s in table('prompts.parquet')}
    r=table('rankings.parquet','track,dimension,eval_round_stage_id,prompt_id,asset_id,evaluator_id')
    lookup=defaultdict(set)
    briefs=defaultdict(set)
    for row in r:
        a,p=row['asset_id'],row['prompt_id']
        assert assets[a]['track']==row['track']==src[p]['track']
        assert src[p]['dimension']==row['dimension']
        lookup[a].add(p)
        briefs[p].add(a)
    assert assets.keys()==lookup.keys() and src.keys()==briefs.keys()
    parent={i:i for i in assets}
    def group(x):
        while parent[x]!=x:x=parent[x]
        return x
    def together(ids):
        reps={group(i)for i in ids}
        for i in reps:parent[i]=min(reps)
    for values in briefs.values():together(values)
    keys=defaultdict(set)
    intents=defaultdict(set)
    for p,s in src.items():
        keys[canonical(s['prompt_text'])].update(briefs[p])
        intents[intent(s['prompt_text'])].update(briefs[p])
    assert min(len(k)for k in intents)>10
    for v in [*keys.values(),*intents.values()]:together(v)
    # Near text variants may otherwise expose the same user intent across tracks.
    similar=0
    tokens={k:set(k.split())for k in intents}
    for a,b in itertools.combinations(intents,2):
        s,t=tokens[a],tokens[b]
        if len(s&t)>=.89*len(s|t):
            together(intents[a]|intents[b]);similar+=1
    text_groups=len({group(x)for x in assets})
    pixels=[];digests=[];sizes=Counter()
    for i in sorted(assets):
        k=assets[i]['image_path']
        file=RAW/k
        assert sha(file)==paths[k]
        with Image.open(file) as im:
            assert im.mode in ('RGB','RGBA') and max(im.size)<6000
            raw=np.asarray(im)[:,:,:3]
            y,x=raw.shape[:2]
            sizes[f'{x}x{y}']+=1
            by,bx=y//16,x//16
            pixels.append(raw[:by*16,:bx*16].reshape(16,by,16,bx,3).mean((1,3)).flatten()/255.)
            digests.append(hashlib.sha256(raw.copy().data).hexdigest())
    delta=squareform(pdist(np.stack(pixels))/np.sqrt(len(pixels[0])))
    a,b=np.where(np.triu(delta<.025,1))
    ids=sorted(assets)
    for i,j in zip(a,b):together([ids[i],ids[j]])
    public={}
    private={}
    order=sorted(assets,key=lambda i:digest('presentation/'+paths[assets[i]['image_path']]))
    position={x:j for j,x in enumerate(order)}
    for i in order:
        family=group(i)
        residue=int(digest('forma-individual-review-v1/'+str(family)),16)%10
        split='fit' if residue<6 else 'dev' if residue<8 else 'test'
        public[str(i)]=dict(image=assets[i]['image_path'],index=position[i],cluster=family,split=split)
        private[str(i)]=dict(source=assets[i]['model'])
    for p,v in briefs.items():assert len({group(i)for i in v})==1
    put(RAW/'assets.json',public)
    put(RAW/'popularity.json',private)
    groups=Counter(s['split'] for s in public.values())
    stats=dict(assets=len(order),distinct_pixel_buffers=len(set(digests)),prompt_ids=len(src),
               different_intents=len(intents),similar_text=similar,after_text=text_groups,near_image=len(a),
               sizes=dict(sizes),splits=dict(groups),large_presentations={str(p):len(k) for p,k in briefs.items() if len(k)!=4},
               clusters={s:len({p['cluster'] for p in public.values() if p['split']==s})for s in ('fit','dev','test')})
    put(D/'families.json',stats)
    print(stats,flush=True)
def labels():
    assets=load(RAW/'assets.json')
    src={s['prompt_id']:s for s in table('prompts.parquet')}
    groups=defaultdict(list)
    for x in table('rankings.parquet'):
        k=(x['track'],x['dimension'],x['eval_round_stage_id'],x['prompt_id'],x['evaluator_id'])
        groups[k].append((x['asset_id'],x['rank']))
    output=defaultdict(list)
    votes=defaultdict(list)
    counts=Counter()
    excluded=Counter()
    for (track,d,stage,p,owner),rows in sorted(groups.items(),key=lambda z:digest(repr(z[0]))):
        ids=[a for a,r in rows]
        if len(ids)!=4 or len(set(ids))!=4:
            excluded['ambiguous_presentations']+=1
            excluded['ambiguous_records']+=len(ids)
            continue
        assert len(set(assets[str(i)]['cluster'] for i in ids))==1
        ranks=dict(rows)
        if any(s is None for s in ranks.values()):
            excluded['missing_presentations']+=1
            continue
        part=assets[str(ids[0])]
        split=part['split']
        shown=sorted(ids,key=lambda i:assets[str(i)]['index'])
        choices=[str(i) for i in shown]
        q=dict(track=track,axis=d,who=digest('memory/'+owner)[:18],cluster=part['cluster'],
               prompt=src[p]['prompt_text'],choices=choices)
        output[split].append(q)
        votes[split].append([ranks[i]for i in shown])
        counts[split+'/'+track+'/'+d]+=1
        excluded['tied_pairs']+=sum(ranks[a]==ranks[b] for a,b in itertools.combinations(shown,2))
    n=sum(len(v)for v in output.values())
    assert n*4+excluded['ambiguous_records']+4*excluded['missing_presentations']==len(table('rankings.parquet'))
    for split in output:
        put(RAW/(split+'-cases.json'),output[split])
        put(RAW/(split+'-grades.json'),votes[split])
    result=dict(presentations=n,counts=dict(counts),excluded=dict(excluded),
        groups=sha(D/'families.json'),source=sha(D/'source.json'))
    put(D/'partition.json',result)
    print(result)
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:
        {'group':inspect,'partition':labels}[cmd]()
