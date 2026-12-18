"""Generic grid adapter. Programs are shared across examples, no task ID dispatch."""
import numpy as np
from collections import Counter
import itertools
from scipy import ndimage

def mode(a):
    return int(np.bincount(a.ravel(),minlength=10).argmax())
def crop(a,m):
    i,j=np.where(m)
    if not len(i):return None
    return a[i.min():i.max()+1,j.min():j.max()+1]
def labels(a,bg,diag=False,mono=False):
    st=ndimage.generate_binary_structure(2,2 if diag else 1)
    if not mono:return ndimage.label(a!=bg,structure=st)[0]
    out=np.zeros_like(a,dtype=int)
    for c in np.unique(a):
        if c==bg:continue
        lab,_=ndimage.label(a==c,structure=st)
        out+=np.where(lab,lab+out.max(),0)
    return out

def views(a):
    yield "raw",a
    bg=mode(a)
    for b in sorted({bg,0}):
        if (a!=b).any():yield f"trim{b}",crop(a,a!=b)
        for diag,mono in itertools.product(range(2),repeat=2):
            lab=labels(a,b,diag,mono)
            groups=[]
            for j,rect in enumerate(ndimage.find_objects(lab),1):
                m=lab[rect]==j
                vals=a[rect]
                h,w=vals.shape
                measures=(int(m.sum()),h*w,len(np.unique(vals[m])),h,w,h*w-int(m.sum()))
                groups.append((measures,vals,np.where(m,vals,b)))
            if not groups:continue
            for k in range(6):
                for f in [min,max]:
                    item=f(groups,key=lambda t:t[0][k])
                    for l in [1,2]:yield f"object{b}-{diag}{mono}-{k}-{f.__name__}-{l}",item[l]
    for c in np.unique(a):
        yield f"box{c}",crop(a,a==c)
        if (a!=c).any():yield f"exclude{c}",crop(a,a!=c)
    for axis in [0,1]:
        for n in range(2,6):
            length=a.shape[axis]
            for gap in [0,1]:
                d=(length-(n-1)*gap)//n
                if d<=0 or n*d+(n-1)*gap!=length:continue
                parts=[np.take(a,range(j*(d+gap),j*(d+gap)+d),axis)for j in range(n)]
                for i,v in enumerate(parts):yield f"part{axis}-{n}-{gap}-{i}",v
                for b in {0,bg}:
                    counts=sum((part!=b).astype(int)for part in parts)
                    for tag,mask in [("all",counts==n),("any",counts>0),("odd",counts%2),("one",counts==1)]:
                        yield f"aggregate{axis}-{n}-{gap}-{b}-{tag}",mask.astype(int)
                    for rev in range(2):
                        v=np.full_like(parts[0],b)
                        for part in (parts[::-1]if rev else parts):v=np.where(part==b,v,part)
                        yield f"overlay{axis}-{n}-{gap}-{b}-{rev}",v
    for color in np.unique(a):
        rows=np.all(a==color,1)
        cols=np.all(a==color,0)
        if rows.any()and cols.any()and not rows.all()and not cols.all():
            yield f"remove{color}",a[~rows][:,~cols]
            rs=ndimage.find_objects(ndimage.label(~rows)[0])
            cs=ndimage.find_objects(ndimage.label(~cols)[0])
            panels=[[a[r[0],c[0]]for c in cs]for r in rs]
            if not panels or not panels[0]:continue
            yield f"compress{color}",np.array([[mode(v)for v in row]for row in panels])
            yield f"different{color}",np.array([[len(np.unique(v))for v in row]for row in panels])
            for b in {0,bg}:
                yield f"mask{color}-{b}",np.array([[int((v!=b).any())for v in row]for row in panels])
    for n in range(2,7):
        if max(a.shape)*n<=30:
            yield f"scale{n}",np.repeat(np.repeat(a,n,0),n,1)
            yield f"repeat{n}",np.tile(a,(n,n))
        if min(a.shape)>=n and a.shape[0]%n==0 and a.shape[1]%n==0:
            yield f"sub{n}",a[::n,::n]
    if max(a.shape)<=5:
        for b in {0,bg}:
            yield f"nested{b}",np.where(np.repeat(np.repeat(a!=b,a.shape[0],0),a.shape[1],1),np.tile(a,a.shape),b)
    if max(a.shape)<=15:
        for i in [0,1]:
            v=np.concatenate([a,np.flip(a,i)],i)
            yield f"mirror{i}",v
            yield f"symmetric{i}",np.concatenate([v,np.flip(v,1-i)],1)

def orient(x,k):
    return np.rot90(x.T if k>=4 else x,k%4)

def exact(xs,ys,queries):
    # Color correspondence is induced only from the training pairs.
    rows=[dict(views(x))for x in xs]
    shapes=[y.shape for y in ys]
    look=None
    for name in rows[0]:
        if not all(name in r for r in rows):continue
        for k in range(8):
            if any((r[name].shape[::-1]if (k%2)^(k>=4)else r[name].shape)!=s for r,s in zip(rows,shapes)):continue
            mapping={}
            good=True
            for row,y in zip(rows,ys):
                v=orient(row[name],k)
                for c in np.unique(v):
                    truth=y[v==c]
                    if not np.all(truth==mapping.setdefault(int(c),int(truth[0]))):
                        good=False;break
                if not good:break
            if not good:continue
            if look is None:look=[dict(views(q))for q in queries]
            if not all(name in d for d in look):continue
            table=np.array([mapping.get(i,i)for i in range(11)])
            return [table[orient(d[name],k)]for d in look],(name,k,mapping)
    return None,None
