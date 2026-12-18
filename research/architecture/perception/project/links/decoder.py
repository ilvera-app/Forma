"""Only Boolean perturbation signatures enter this module."""
from collections import defaultdict
def probes(n):
    return [[bool(i>>j&1)^invert for i in range(1,n+1)]
            for j in range(n.bit_length()) for invert in (False,True)]

def pairs(left,right):
    def index(rows):
        groups=defaultdict(list)
        for col,values in enumerate(zip(*rows,strict=True)):
            if all(a!=b for a,b in zip(values[::2],values[1::2],strict=True)):
                groups[values].append(col)
        return groups
    a,b=index(left),index(right)
    return {idx[0]:b[k][0] for k,idx in a.items() if len(idx)==1 and len(b[k])==1}

def paths(actions,local,storage,display,cell_edits,rerender):
    code=pairs(actions,local)
    cells=pairs(actions,storage)
    direct=pairs(actions,display)
    through=pairs(cell_edits,rerender)
    return {i:(code[i],j,direct[i]) for i,j in cells.items()
            if i in code and i in direct and through.get(j)==direct[i]}
