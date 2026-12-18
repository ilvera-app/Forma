"""Pin additional static resources for a sandboxed browser rendering of client-side pages."""
from frontier_inputs import *
def additional():
    articles=inventory()
    manifest=listing()
    choices=[r for k,r in manifest.items() if k.startswith('outputs/')and tuple(k.split('/')[1:3])in articles
             and Path(k).suffix.lower()in ('.js','.mjs','.json','.txt','.eot')]
    print('static dependencies',len(choices),sum(x['size']for x in choices),flush=True)
    records={}
    with ThreadPoolExecutor(max_workers=2)as pool:
        for i,(name,record) in enumerate(pool.map(download,choices)):
            records[name]=record
            if (i+1)%75==0:print('linked',i+1,flush=True)
    put(P/'manifest-linked.json',records)
if __name__=='__main__':
    assert __debug__
    additional()
