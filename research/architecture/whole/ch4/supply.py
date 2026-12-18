"""Data-only imports. No execution of downloaded scripts. Hold grades apart."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from releases import get,put,sha,load,json,verified,hashbytes,re
from concurrent.futures import ThreadPoolExecutor

CACHE=ROOT/'raw'
DATA='calista-ai/website-aesthetics-datasets'
COMMIT='b45fb864e819425f5dbf43023c7c2000484b8822'
VISION='facebook/dinov2-small'
VREV='ed25f3a31f01632728cabb09d1542f84ab7b0056'
DINO=CACHE/'dino'

def hf(repo,rev,target,files):
    target.mkdir(exist_ok=True,parents=True)
    listing=target/'listing.json'
    if not listing.exists():
        info=json.loads(get('https://huggingface.co/api/models/'+repo+'/revision/'+rev+'?blobs=true',1000000))
        assert info['sha']==rev and not info['gated']
        put(listing,info['siblings'])
    objects={}
    for entry in load(listing):
        key=entry['rfilename']
        if key not in files:continue
        p=target/key
        url='https://huggingface.co/'+repo+'/resolve/'+rev+'/'+key
        if key.endswith('.safetensors'):
            assert entry['size']<350_000_000 and entry['size']==entry['lfs']['size']
            if not p.exists():
                raw=get(url,entry['size'])
                assert len(raw)==entry['size'] and hashbytes(raw)==entry['lfs']['sha256']
                with p.open('xb')as f:f.write(raw)
            assert sha(p)==entry['lfs']['sha256']
            objects[key]=dict(bytes=p.stat().st_size,digest=sha(p),url=url)
        else:
            objects[key]=verified(target,key,url,entry['size'],entry['blobId'])
    assert set(objects)==set(files)
    put(target/'sources.json',objects)
    print(repo,'verified',len(objects),flush=True)

def sites():
    dest=CACHE/'calista'
    dest.mkdir(exist_ok=True,parents=True)
    tree=dest/'tree.json'
    if not tree.exists():
        listing=json.loads(get('https://api.github.com/repos/'+DATA+'/git/trees/'+COMMIT+'?recursive=1',4_000_000))
        assert listing['sha']==COMMIT and not listing['truncated']
        put(tree,[item for item in listing['tree'] if item['type']=='blob'])
    def path(item):
        key=item['path']
        if key in ['README.md','LICENSE']:return 'source/'+key
        if key.startswith('comparison-based-dataset/images/'):return 'sites/'+key.split('/')[-1]
        if key.startswith('rating-based-dataset/images/'):return key.split('images/')[1]
        if key.startswith('rating-based-dataset/preprocess/')and key.endswith(('train_means_list.csv','test_list.csv')):return 'ratings/'+key.split('/')[-1]
        if key.startswith('comparison-based-dataset/data/')and key.endswith('.json'):return 'votes/'+key.split('/')[-1]
    def obj(item):
        local=path(item)
        assert re.fullmatch(r'[\w-]+/[\w.]+',local)
        loc=dest/local
        loc.parent.mkdir(exist_ok=True,parents=True)
        return local,verified(loc.parent,loc.name,'https://raw.githubusercontent.com/'+DATA+'/'+COMMIT+'/'+item['path'],item['size'],item['sha'])
    keys=[it for it in load(tree) if path(it)]
    with ThreadPoolExecutor(max_workers=5)as pool:objs=dict(pool.map(obj,keys))
    assert len(objs)==len(keys)==517
    put(dest/'sources.json',objs)
    print('verified',len(objs),flush=True)

if __name__=='__main__':
    assert __debug__
    for step in sys.argv[1:]:
        if step=='vision':hf(VISION,VREV,DINO,['config.json','preprocessor_config.json','model.safetensors','README.md'])
        elif step=='pages':sites()
        else:raise ValueError(step)
