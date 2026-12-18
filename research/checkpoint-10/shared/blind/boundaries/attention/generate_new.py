from core import *
from collect import history,random
def main():
    known={tuple(k) for name in ('dev','eval') for _,k,*_ in json.loads((D/(name+'.json')).read_text())}
    rng=random.Random(984241)
    rows=[];keys=[]
    while len(rows)<1200:
        n=rng.randint(2,28);p=rng.randrange(n);k=rng.randint(17,25)
        key=(n,p,rng.randint(0,n),k,rng.randint(0,k),bool(rng.randrange(2)),bool(rng.randrange(2)),rng.randrange(p,n))
        if key in known:continue
        known.add(key);keys.append(key);rows.append(history(key,len(rows)%2))
    np.save(A/'new.npy',np.array(rows,np.uint16))
    (A/'new-shapes.json').write_text(json.dumps(keys))
if __name__=='__main__':main()

