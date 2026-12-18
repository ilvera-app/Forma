import random
from jinja2 import Environment,DictLoader,TemplateNotFound

def mask(slots):return sum(1<<i for i in slots)

def config(n,seed):
    rng=random.Random(seed)
    return rng,rng.sample(range(n),n)

def groups(n,seed,sizes):
    _,p=config(n,seed)
    start=0
    out=[]
    for length in sizes:
        out.append(mask(p[start:start+length]))
        start+=length
    return out

def cases():
    yield 'original',64,[1<<2,mask([5,45])],128
    for seed in range(410,422):
        rng,p=config(16,seed)
        yield str(seed),16,[mask(rng.sample(p,k)) for k in (1,2,2,3,4,5)],256
    for seed,n,lengths in [(510,65536,[1,4096]),(511,262144,[512]),(512,4096,[4096])]:
        yield str(seed),n,groups(n,seed,lengths),65536
    head,*tails=groups(4096,610,[4]*4)
    yield '610',4096,[head|tail for tail in tails],4096
    yield '611',4096,groups(4096,611,[8]*3),4096
    yield '710',1024,groups(1024,710,[1,256]),8192
    yield '810',256,groups(256,810,[2]*20),2048
    yield '811',64,groups(64,811,[2]*8),1024
    yield '812',1024,groups(1024,812,[128]),32
    yield 'missing',64,[1<<2,mask([5,45])],128
    yield 'repair',64,[1<<2,mask([5,45])],128

def jinja():
    _,p=config(1024,710)
    files={i:f'assets/item-{i}.html' for i in p}
    base=files[p[0]]
    banners=[files[i] for i in p[1:257]]
    def fails(off):
        sources={path:'ok' for i,path in files.items() if not (off>>i)&1}
        env=Environment(loader=DictLoader(sources),cache_size=0)
        try:
            return env.get_template(base).render()+env.select_template(banners).render()!='okok'
        except TemplateNotFound:return True
    return fails

def simulated(edges):
    def fails(off):
        return any(off & edge == edge for edge in edges)
    return fails
