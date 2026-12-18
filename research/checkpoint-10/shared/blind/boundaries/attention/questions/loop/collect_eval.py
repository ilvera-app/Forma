from judge import *
from bench import rows
from extract import template
import ast,sysconfig,warnings
def collect():
    warnings.simplefilter('ignore')
    tables={d:grids(d)[0] for d in range(2,6)}
    syntax=set();seen=set();out=[];reject=Counter()
    def fingerprint(d,e):
        y=oracle(e,tables[d])
        return (d,min(signature(y),signature(1-y))),y.mean()
    for _,_,_,d,e in list(rows('templates.jsonl'))+read(P/'all.json'):
        syntax.add(str(e))
        if d in tables and valid(e):
            seen.add(fingerprint(d,e)[0])
    packages='click cloudpickle colorama contourpy cycler dateutil filelock functorch h11 httpcore2 httpx2 idna jaxlib markdown_it markupsafe mpl_toolkits opt_einsum pkg_resources psutil pyparsing pysat regex safetensors shellingham tokenizers torchgen tqdm typer typing_inspection yaml z3'.split()
    std=Path(sysconfig.get_paths()['stdlib'])
    def walk():
        for pkg in packages:
            base=Path(sysconfig.get_paths()['purelib'])/pkg
            for path in sorted(base.rglob('*.py')):yield pkg,path,base
        for path in sorted(std.glob('*.py')):yield 'stdlib',path,std
        for sub in sorted(std.iterdir()):
            if sub.is_dir() and (sub/'__init__.py').is_file() and sub.name not in ('site-packages','ensurepip'):
                for path in sorted(sub.rglob('*.py')):yield 'stdlib',path,std
    for pkg,path,base in walk():
        if path.stat().st_size>500000:continue
        try:root=ast.parse(path.read_bytes())
        except (ValueError,SyntaxError,RecursionError):continue
        for n in ast.walk(root):
            if not isinstance(n,(ast.If,ast.IfExp,ast.While,ast.Assert)):continue
            try:d,e=template(n.test)
            except (ValueError,RecursionError):continue
            if d not in tables or len(json.dumps(e))>300 or not supported(e):continue
            if str(e) in syntax:reject['syntax']+=1;continue
            sig,p=fingerprint(d,e)
            if sig in seen:reject['behavior']+=1;continue
            if min(p,1-p)<.05:reject['imbalanced']+=1;continue
            out.append([pkg,str(path.relative_to(base)),n.lineno,d,e])
            seen.add(sig);syntax.add(str(e))
    print(len(out),Counter(r[0] for r in out),reject)
    (ROOT/'test.json').write_text(json.dumps(out))
if __name__=='__main__':collect()
