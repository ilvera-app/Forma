from design import *
import ast,sysconfig,warnings
from extract import template
from bench import valid
def main():
    warnings.simplefilter('ignore')
    tables={d:points(d,512,np.random.default_rng(1171+d),set(map(tuple,pool(d)[0]))) for d in range(2,6)}
    syntax=set();seen=set()
    def fingerprint(d,e):
        y=oracle(e,tables[d])
        return (d,min(np.packbits(y).tobytes(),np.packbits(1-y).tobytes())),y.mean()
    for _,_,_,d,e in rows('templates.jsonl'):
        syntax.add(str(e))
        if d in tables and valid(e):
            seen.add(fingerprint(d,e)[0])
    out=json.loads((P/'cases.json').read_text())
    for _,_,_,d,e in out:syntax.add(str(e));seen.add(fingerprint(d,e)[0])
    packages='packaging pydantic PIL networkx scipy matplotlib mpmath torch sklearn numpy fsspec jax rich sympy fontTools narwhals joblib huggingface_hub pypdf setuptools transformers jinja2 pip pygments anyio'.split()
    for pkg in packages:
        base=Path(sysconfig.get_paths()['purelib'])/pkg
        paths=sorted(base.rglob('*.py'),key=lambda p:hashlib.sha256(str(p.relative_to(base)).encode()).digest())
        start=len(out)-sum(r[0]==pkg for r in out)
        if len(out)-start>=120:continue
        for path in paths[150:]:
            if path.stat().st_size>300000:continue
            try:root=ast.parse(path.read_bytes())
            except (ValueError,SyntaxError,RecursionError):continue
            for n in ast.walk(root):
                if not isinstance(n,(ast.If,ast.IfExp,ast.While,ast.Assert)):continue
                try:d,e=template(n.test)
                except (ValueError,RecursionError):continue
                if d not in tables or str(e) in syntax or len(json.dumps(e))>300 or not valid(e):continue
                sig,p=fingerprint(d,e)
                if sig in seen or min(p,1-p)<.05:continue
                out.append([pkg,str(path.relative_to(base)),n.lineno,d,e])
                seen.add(sig);syntax.add(str(e))
                if len(out)-start==120:break
            if len(out)-start==120:break
        print(pkg,len(out)-start,flush=True)
    (P/'all.json').write_text(json.dumps(out))
    print('total',len(out),flush=True)
if __name__=='__main__':main()

