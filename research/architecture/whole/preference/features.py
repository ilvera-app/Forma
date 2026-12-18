"""Numerical measurements only. Same sampling area and relative scale for every alternative."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from read_release import *
from PIL import Image
import numpy as np
from scipy import ndimage
def reduce(a,n):
    h,w=a.shape[:2]
    return a.reshape(n,h//n,n,w//n,*a.shape[2:]).mean((1,3),dtype='f')
def entropy(p):
    p=p.astype(float)/max(p.sum(),1.e-10)
    return float(-p@np.log(p.clip(1.e-20)))
def summary(x):
    return [x.mean(),x.std(),*np.quantile(x,[.01,.05,.25,.5,.75,.9,.95,.99])]
def profile(f):
    y,x=np.indices(f.shape,dtype='f')/len(f)
    weight=f.sum()+1.e-6
    gx,gy=(f*x).sum()/weight,(f*y).sum()/weight
    a,b=x-gx,y-gy
    return [*summary(f),float((f>.01).mean()),float((f>.25).mean()),gx,gy,
            (a*a*f).sum()/weight,(a*b*f).sum()/weight,(b*b*f).sum()/weight,
            abs(f-f[::-1]).mean(),abs(f-f[:,::-1]).mean(),abs(f-f[::-1,::-1]).mean(),
            *reduce(f,3 if len(f)%3==0 else 4).ravel()]
def periodic(f):
    v=f-f.mean()
    total=np.square(v).mean()+1.e-6
    rows=[]
    for a in range(2):
        p=f.mean(a)
        rows.extend(summary(p)+summary(abs(np.diff(p))))
        rows.extend(np.mean(v[:-d]*v[d:])/total for d in (1,2,4,8,16,24,32,64))
        v=v.T
    return rows

def extract(path):
    with Image.open(path) as im:
        h,w=im.size
        assert h==w and w in (1024,3072)
        pixels=np.asarray(im)
        # Measure foreground contribution relative to white. Do not count hidden RGB values.
        alpha=pixels[:,:,3] if pixels.shape[2]>3 else None
        opacity=(1. if alpha is None else float(alpha.mean()/255.))
        if opacity==1.:f=reduce(pixels[:,:,:3],256)/255.
        else:
            f=np.stack([1.-reduce((255.-pixels[:,:,k].astype('f'))*alpha,256)/65025. for k in range(3)],axis=2)
        tech=[w,path.stat().st_size/1.e6,*[float(im.format==k)for k in ('JPEG','PNG','WEBP')]]
    l=f@np.array([.2126,.7152,.0722],dtype='f')
    red,green,blue=f.transpose(2,0,1)
    chroma=f.max(2)-f.min(2)
    a=red-.5*(green+blue);b=np.sqrt(.75)*(green-blue)
    hue=(np.arctan2(b,a)+np.pi)/(2*np.pi)
    palette=[]
    for x in [red,green,blue,l,hue,chroma]:
        hist=np.histogram(x,bins=16,range=(0,1))[0]/x.size
        palette.extend([*summary(x),*hist,entropy(hist)])
    for bins in (3,6,12):
        levels=np.minimum(bins-1,(f*bins).astype(int))
        idx=levels@np.array([1,bins,bins**2])
        occupancy=np.bincount(idx.flatten())/idx.size
        palette.extend([entropy(occupancy),*sorted(occupancy,reverse=True)[:1],
                        *(sum(sorted(occupancy,reverse=True)[:n]) for n in (2,4,8,16))])
    for n in (1,2,3,4,6,8):
        vector=chroma*np.exp(2.j*np.pi*n*hue)
        palette.extend([abs(vector.mean()),vector.mean().real,vector.mean().imag])
    shapes=[];spatial=[];detail=[]
    for radius in (0.,1.5,4.):
        x=ndimage.gaussian_filter(l,radius) if radius else l
        gx=ndimage.sobel(x,axis=1)/8
        gy=ndimage.sobel(x,axis=0)/8
        energy=np.hypot(gx,gy)
        theta=np.arctan2(gy,gx)
        angle=np.histogram(theta,bins=24,range=(-np.pi,np.pi),weights=energy)[0]
        shapes.extend([*angle/energy.size,entropy(angle)])
        for k in (1,2,4,8):
            shapes.append(abs((energy*np.exp(1.j*k*theta)).mean())/(energy.mean()+1.e-8))
        for layer in (energy,abs(gx),abs(gy),np.minimum(energy*8.,1.)):
            shapes.extend(profile(layer)+periodic(layer))
        spatial.extend(reduce(energy,8).ravel())
        for threshold in (.02,.075,.15):
            strong=energy>threshold
            detail.append(strong.mean())
            tags,count=ndimage.label(strong)
            sizes=np.bincount(tags.ravel())[1:]
            detail.extend([np.log1p(count),np.sum(sizes<10),np.sum(sizes>=50),np.sum(sizes>=150)])
            detail.extend(summary(np.log1p(np.r_[0,sizes])))
    for x in (l,chroma,abs(a),abs(b),abs(l-ndimage.gaussian_filter(l,8.))):
        shapes.extend(profile(x)+periodic(x))
        spatial.extend(reduce(x,8).ravel())
    for k in (4,8,16,32):
        for x in (l,chroma):
            variance=(reduce(x*x,k)-reduce(x,k)**2).clip(min=0.)
            detail.extend(summary(variance))
            detail.extend([np.mean(variance<.0004),np.mean(variance>.025)])
    return dict(palette=palette,shapes=shapes,detail=detail,spatial=spatial,technical=tech+[opacity],visibility=reduce(f,16).ravel())

def run():
    source=load(RAW/'images.json')
    assets=sorted(load(RAW/'assets.json').values(),key=lambda x:x['index'])
    columns=defaultdict(list)
    t=time.perf_counter()
    for i,v in enumerate(assets):
        assert v['index']==i
        path=RAW/v['image']
        assert sha(path)==source[v['image']]
        row=extract(path)
        for k,z in row.items():columns[k].append(z)
        if i%80==0:print('input',i,round(time.perf_counter()-t,1),flush=True)
    records={}
    for k,v in columns.items():
        a=np.array(v,dtype='f')
        assert np.isfinite(a).all() and len(a)==644
        path=RAW/(k+'.npy')
        if path.exists():assert np.array_equal(a,np.load(path,allow_pickle=False))
        else:np.save(path,a,allow_pickle=False)
        records[k]=dict(digest=sha(path),width=a.shape[1])
    from scipy.spatial.distance import pdist,squareform
    dist=squareform(pdist(np.stack(columns['visibility']))/np.sqrt(768))
    a,b=np.where(np.triu(dist<.025,1))
    assert all(assets[i]['cluster']==assets[j]['cluster']for i,j in zip(a,b))
    put(D/'features.json',dict(data=records,inputs=sha(RAW/'images.json'),source=sha(D/'features.py'),
                              transparent=sum(v[-1]<1. for v in columns['technical']),close=int(len(a))))
    print('measurements',records,'seconds',round(time.perf_counter()-t,1),flush=True)
if __name__=='__main__':run()
