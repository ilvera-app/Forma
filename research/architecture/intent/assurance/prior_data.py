"""Reproduce the 656 earlier training items without loading benchmark labels or models."""
import ast,random
from pathlib import Path
I=Path(__file__).resolve().parents[1]
def previous():
    env=dict(G=I/'goals',random=random,LABEL=['personal','shared','timed','clarify'])
    for filename,name in [('receipts','extra'),('negotiation','variations'),('responsibility','trainset')]:
        path=I/'repair'/(filename+'.py')
        nodes=[n for n in ast.parse(path.read_text(encoding='utf8')).body if isinstance(n,ast.FunctionDef) and n.name==name]
        assert len(nodes)==1
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),env)
    rows=env['trainset']()
    assert len(rows)==656
    return rows
