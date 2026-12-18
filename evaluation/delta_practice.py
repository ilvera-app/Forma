"""Learn effects on separate practice code. Filter duplicate function names and token skeletons."""
from discovery.delta_code import *
from evaluation.delta_archive import canon
from concurrent.futures import ProcessPoolExecutor
from discovery.joint_guest import PROGRAM,suite
import sys
A=P/"practice"
H=STATE/"joint-v1/human"
def skeleton(src):
    return key(canon(tokenize_line(src)))
def split():
    targets=read(H/"public.json")
    seen=set(v["entry_point"]for v in targets)
    shapes=set(skeleton(v["buggy_solution"])for v in targets)
    valid=[]
    for r in read(A/"mbpp.json"):
        src=r["code"].replace("\r","")
        if len(src)>600 or r["test_setup_code"].strip()or not r["test_list"]:continue
        try:
            t=ast.parse(src)
            fs=[n for n in t.body if isinstance(n,ast.FunctionDef)]
            if len(fs)!=1 or fs[0].name in seen:continue
            if not all(isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))for n in t.body):continue
            shape=skeleton(ast.unparse(fs[0]).partition(":\n")[2])
            if shape in shapes:continue
            if any(not isinstance(ast.parse(s).body[0],ast.Assert)for s in r["test_list"]):continue
            seen.add(fs[0].name)
            shapes.add(shape)
            valid.append((src,r["test_list"]))
        except (ValueError,SyntaxError,IndexError):continue
    random.Random(3311).shuffle(valid)
    return valid[:336]
def init():
    global rules
    warnings.simplefilter("ignore")
    rules=model()
def legal(src):
    out=[]
    for e in mutations(src):
        try:ast.parse(patch(src,[e]))
        except (ValueError,SyntaxError):continue
        out.append(e)
    return out
def make(block):
    idx,rows=block
    f=A/f"changes-{idx}.json"
    if f.exists():return sha(f)
    packs=[]
    for src,checks in rows:
        opts=legal(src)
        random.Random(key(src)).shuffle(opts)
        packs.append([(s,checks)for s in [src]+[patch(src,[e])for e in opts[:7]]])
    first=iter(execute(sum(packs,[])))
    jobs=[]
    for group in packs:
        baseline=next(first)
        resp=[next(first)for _ in group[1:]]
        if not baseline or not all(baseline[0]):continue
        for (src,checks),bad in zip(group[1:],resp):
            if not bad or all(bad[0]):continue
            opts=legal(src)
            opts+=options(src,0,rules,opts)
            random.Random(key(src)).shuffle(opts)
            gold=ast.dump(ast.parse(group[0][0]))
            # Include a known reversible transition if the vocabulary can express it.
            hit=next((e for e in opts if ast.dump(ast.parse(patch(src,[e])))==gold),None)
            if hit:opts.remove(hit);opts.insert(0,hit)
            opts=opts[:20]
            random.Random(key(checks)).shuffle(opts)
            jobs.append((src,checks,bad,opts))
            break
    output=[]
    for src,checks,bad,opts in jobs:
        results=execute([(patch(src,[e]),checks)for e in opts])
        output.append(dict(source=src,baseline=bad,actions=opts,outcomes=[r[0]if r else None for r in results]))
    return seal(f,output)
def main():
    rows=split()
    info=dict(n=len(rows),code=sha(__file__),source=sha(HOME/"discovery/delta_code.py"),tasks=key(rows))
    seal(D/"practice.json",info)
    with ProcessPoolExecutor(4,initializer=init)as pool:
        hashes=list(pool.map(make,enumerate([rows[i:i+6]for i in range(0,len(rows),6)])))
    print(len(rows),len(hashes))
    seal(D/"practice-lock.json",dict(files=hashes,protocol=key(info)))
if __name__=="__main__":main()
