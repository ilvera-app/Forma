"""No task-specific formula, hidden operator name or source input."""
from base import *
raw={'add':operator.add,'sub':operator.sub,'mul':operator.mul,'div':operator.floordiv}
def run():
    data=load('lessons.json');x=data['x']
    targets=[tuple(row['y']) for row in data['lessons']]
    solutions={};audit=[];tick=time.perf_counter()
    # Enumerate every ordered binary tree over two input slots and four primitive actions.
    # A subprogram undefined on an observation is invalid in any strict parent.
    layers=[[('a',tuple(i for i,j in x)),('b',tuple(j for i,j in x))]]
    for size in range(4):
        tried=2 if size==0 else 0
        if size:
            layer=[]
            for j in range(size):
                for (s,a),(t,b),(op,f) in itertools.product(layers[j],layers[size-1-j],raw.items()):
                    tried+=1
                    try:y=tuple(map(f,a,b))
                    except ZeroDivisionError:continue
                    layer.append(([op,s,t],y))
            layers.append(layer)
        for e,y in layers[size]:
            if y in targets:solutions.setdefault(targets.index(y),dict(size=size,body=e))
        audit.append([size,tried,len(layers[size]),len({z for s,z in layers[size]}),len(solutions)])
    save('library.json',[dict(id=i,owners=data['lessons'][i]['owners'],**s) for i,s in sorted(solutions.items())])
    print('size generated defined distinct lessons-solved',audit)
    print('library',load('library.json'))
    print('seconds',round(time.perf_counter()-tick,4))
    # Negative control. A finite miss does not exclude larger representations.
    assert not any(y==tuple(a**5 for a,b in x) for level in layers for _,y in level)
if __name__=='__main__':run()
