"""Read-only screen measurements. Split by app and coarse near-duplicate clusters."""
from acquire import D,RAW,ratings,sha,load,put,sys,hashlib,Counter,defaultdict,json,io
import os,ast,math,random,time
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from PIL import Image
from scipy.spatial.distance import pdist
sys.path.insert(0,str(D.parents[1]/'intent/vision-check'))
from measure import image_stats
AXES=['design_quality_rating','aesthetics_rating','usability_rating','learnability','efficency']
STANDARD='5afa71f6e09a5af8b8964a3e119686e36225284bf9975d7b8cb3e342b1e7736e'
def stable(text):return hashlib.sha256(text.encode()).hexdigest()
def stats(field):
    return [field.mean(),field.std(),np.mean(field<.02),np.mean(field>.98),*np.quantile(field,[.05,.25,.5,.75,.95])]

def block(a,h,w):
    y,x=a.shape[:2]
    return a[:y//h*h,:x//w*w].reshape(h,y//h,w,x//w,*a.shape[2:]).mean((1,3))

def measure(src):
    fingerprint,summary=image_stats(src)
    # Analyze only pixel values at normalized coordinates. The file-size and dimension control is separate.
    with Image.open(io.BytesIO(src)) as im:
        assert im.mode in ('RGB','RGBA')
        raw=np.asarray(im)
        h,w=raw.shape[:2]
        ix=(np.arange(160)+.5)*w/160
        iy=(np.arange(288)+.5)*h/288
        pixels=raw[iy.astype(int)[:,None],ix.astype(int)[None,:],:3].astype('f')/255.
    light=pixels@np.array([.2126,.7152,.0722],dtype='f')
    chroma=pixels.max(2)-pixels.min(2)
    dx=np.abs(np.diff(light,axis=1,prepend=light[:,:1]))
    dy=np.abs(np.diff(light,axis=0,prepend=light[:1]))
    fields=[light,chroma,dx,dy,(light>.94).astype('f'),(light<.1).astype('f'),
            np.minimum(dx*8,1.),np.minimum(dy*8,1.),np.minimum(chroma*4,1.)]
    extras=[]
    for a in fields:
        for axis in (0,1):
            proj=a.mean(axis=axis)
            extras.extend(stats(proj))
            extras.extend(stats(np.abs(np.diff(proj))))
            centered=proj-proj.mean()
            for step in (1,2,4,8,16,24,32):
                extras.append(np.mean(centered[:-step]*centered[step:])/(centered.var()+1e-6))
        for region in [a[:48],a[48:-48],a[-48:],a[:,20:-20],a[:,:20],a[:,-20:]]:
            extras.extend([region.mean(),region.std()])
    local=np.stack([*pixels.transpose(2,0,1),*fields],axis=2)
    # Separate long-range structure, visual hierarchy and repeated layout from global appearance.
    features=[]
    for h1,w1 in ((2,2),(4,4),(12,8),(24,16)):
        grid=block(local,h1,w1)
        features.extend(grid.ravel())
        extras.extend(grid.std((0,1)))
        for val in (np.diff(grid,axis=0),np.diff(grid,axis=1),grid-grid[:,::-1]):
            extras.extend(abs(val).mean((0,1)))
            extras.extend(abs(val).std((0,1)))
    tech=[summary['width'],summary['height'],np.log1p(summary['bytes'])]
    return dict(raw=fingerprint,probe=tech,base=summary['features'],extra=extras,
                spatial=features,coarse=block(pixels,20,12).ravel())

def assign(packages,numeric,ids):
    parent=list(range(len(ids)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    def merge(i,j):
        a,b=root(i),root(j)
        parent[max(a,b)]=min(a,b)
    for group in (packages,ids):
        previous={}
        for i,k in enumerate(group):
            merge(i,previous.setdefault(k,i))
    distance=pdist(numeric,metric='cityblock')/numeric.shape[1]
    near=np.flatnonzero(distance<.025)
    a,b=np.triu_indices(len(ids),k=1)
    for i,j in zip(a[near],b[near],strict=True):merge(i,j)
    names=defaultdict(set)
    for i,p in enumerate(packages):names[root(i)].add(p)
    families=[stable('forma-screen-1204/'+min(names[root(i)])) for i in range(len(ids))]
    split=['fit' if q<=5 else 'dev' if q<=7 else 'test' for q in (int(s,16)%10 for s in families)]
    return families,split,len(near)

def screen():
    assert sha(D.parents[1]/'intent/vision-check/measure.py')==STANDARD
    verify=load(RAW/'verified.json')
    users=load(RAW/'screens.json')
    source=load(D/'sources.json')
    assert set(users)==set(verify) and len(verify)==1000
    assert sha(RAW/'screens.json')==source['coverage']
    ids=sorted(users,key=lambda k:stable('order/'+k))
    data=defaultdict(list)
    for j,k in enumerate(ids):
        path=RAW/'screens'/(k+'.image')
        assert sha(path)==verify[k]
        m=measure(path.read_bytes())
        for part,x in m.items():data[part].append(x)
        if j%200==0:print('measured',j,flush=True)
    for part in ('base','spatial','extra','probe','coarse'):
        x=np.stack(data[part]).astype('f')
        assert np.isfinite(x).all()
        f=RAW/(part+'.npy')
        if f.exists():assert np.allclose(x,np.load(f),atol=1.e-6)
        else:np.save(f,x,allow_pickle=False)
    projects=[users[k]['package'] for k in ids]
    groups,split,near=assign(projects,np.stack(data['coarse']),data['raw'])
    meta=[dict(id=k,project=stable(p),cluster=g,split=s,screen=h) for k,p,g,s,h in zip(ids,projects,groups,split,data['raw'],strict=True)]
    put(RAW/'splits.json',meta)
    info={}
    for s in ('fit','dev','test'):
        panel=[v for v in meta if v['split']==s]
        info[s]=dict(screens=len(panel),apps=len({v['project'] for v in panel}),families=len({v['cluster'] for v in panel}))
    print(info,'near pairs',near,'identical',len(ids)-len(set(data['raw'])),flush=True)
    put(D/'population.json',dict(groups=info,close_pairs=near,unique_images=len(set(data['raw']))))
def partition():
    meta=load(RAW/'splits.json')
    assert sha(RAW/'uicrit.csv')==load(D/'sources.json')['ratings_file']
    by=defaultdict(list)
    for r in ratings():
        by[r['rico_id']].append(r)
    for s in ('fit','dev','test'):
        private=[]
        public=[]
        for i,row in enumerate(meta):
            if row['split']!=s:continue
            entries=by[row['id']]
            assert entries
            values=[[float(e[k]) if e[k].strip() else None for k in AXES] for e in entries]
            assert all(z is None or math.isfinite(z) and 1<=z<=(10 if i<3 else 5) for v in values for i,z in enumerate(v))
            public.append(dict(index=i,cluster=row['cluster'],project=row['project'],n=len(entries)))
            private.append(values)
        put(RAW/(s+'-targets.json'),private)
        put(RAW/(s+'-rows.json'),public)
        # A mismatched source list gives no reliable way to attribute the critique.
        assisted=[]
        for item,labels in zip(public,private,strict=True):
            entry=by[meta[item['index']]['id']][0]
            who=ast.literal_eval(entry['comments_source'])
            text=ast.literal_eval(entry['comments'])
            safe=[v for u,v in zip(who,text) if u=='human'] if len(who)==len(text) else []
            assisted.append(dict(opinion=labels[0],critique=' '.join(safe),aligned=len(who)==len(text)))
        put(RAW/(s+'-assisted.json'),assisted)
    print('Rating and feature files separated.',flush=True)
if __name__=='__main__':
    assert __debug__
    if '--labels' not in sys.argv:screen()
    partition()
