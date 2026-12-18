from base import *
from bench import rows
from extract import template
import ast,textwrap,subprocess,warnings
def sample():
    warnings.simplefilter('ignore')
    tables={d:grids(d)[0] for d in range(2,6)}
    known=set();seen=set()
    def fp(d,e):
        y=oracle(e,tables[d])
        return (d,min(signature(y),signature(1-y))),y.mean()
    templates=list(rows('templates.jsonl'))
    blocked={templates[i][0].split('/')[0].lower() for i,d,*_ in next(rows('manifest.json')) if 2<=d<=5}
    for _,_,_,d,e in templates+read(P/'all.json')+batch():
        known.add(str(e))
        if d in tables and valid(e):seen.add(fp(d,e)[0])
    for split in ['validation','test']:
        process=subprocess.Popen(['node','source.mjs',split],cwd=HERE,stdout=subprocess.PIPE,creationflags=subprocess.IDLE_PRIORITY_CLASS)
        output=[];authors=set();counts=Counter()
        for line in process.stdout:
            repo,code,url=json.loads(line)
            owner=repo.split('/')[0].lower()
            if owner in blocked:counts['blocked functions']+=1;continue
            authors.add(owner)
            if not code or len(code)>25000:continue
            try:root=ast.parse(textwrap.dedent(code))
            except (SyntaxError,ValueError,RecursionError):continue
            for n in ast.walk(root):
                if not isinstance(n,(ast.If,ast.While,ast.Assert,ast.IfExp)):continue
                try:d,e=template(n.test)
                except (ValueError,RecursionError):continue
                if d not in tables or not valid(e) or len(json.dumps(e))>300:continue
                if str(e) in known:counts['duplicate']+=1;continue
                key,p=fp(d,e)
                if key in seen:counts['same screen']+=1;continue
                if min(p,1-p)<.05:counts['imbalanced']+=1;continue
                known.add(str(e));seen.add(key)
                output.append([repo,url,n.lineno,d,e])
        assert process.wait()==0
        print(split,len(output),'owners',len({r[0].lower().split('/')[0] for r in output}),counts,flush=True)
        blocked.update(authors)
        (HERE/(split+'.json')).write_text(json.dumps(output))
if __name__=='__main__':sample()
