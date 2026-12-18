"""Direct literal evidence only. New tasks are never imported or executed."""
from .falsify_sources import *
from .focus_teacher import examples
from .cross_descriptions import norm,CROSS
from .outside import TEST
from collections import defaultdict,Counter
from forma.concepts import same,value
import ast,re,warnings
from pathlib import PurePosixPath

def extract():
    for repo in PINS:
        with zipfile.ZipFile(path(repo))as archive:
            for file in sorted(archive.namelist()):
                name=PurePosixPath(file)
                if archive.getinfo(file).file_size>600000:continue
                if name.name=="canonical-data.json":
                    doc=json.loads(archive.read(file))
                    def walk(items):
                        for item in items:
                            if "cases"in item:yield from walk(item["cases"])
                            elif "property"in item and "input"in item and "expected"in item:
                                pairs=sorted(item["input"].items())
                                yield (repo,name.parent.name,item["property"]),tuple(k for k,v in pairs),[v for k,v in pairs],item["expected"]
                    yield from walk(doc["cases"])
                elif repo.startswith("The")and file.endswith(".py"):
                    try:tree=ast.parse(archive.read(file))
                    except (ValueError,SyntaxError,UnicodeError):continue
                    for node in tree.body:
                        if not isinstance(node,ast.FunctionDef)or node.name.startswith("_"):continue
                        for line,result in re.findall(r"(?m)^[ \t]*>>>[ \t]+([^\n]+)\n[ \t]*([^\n]+)",ast.get_docstring(node)or ""):
                            try:
                                exp=ast.parse(line.strip(),mode="eval").body
                                if not isinstance(exp,ast.Call)or exp.keywords or not isinstance(exp.func,ast.Name)or exp.func.id!=node.name:continue
                                args=list(map(ast.literal_eval,exp.args))
                                y=ast.literal_eval(result.strip())
                                yield (repo,"/".join(name.parts[1:]),node.name),tuple(range(len(args))),args,y
                            except (SyntaxError,ValueError,TypeError,ArithmeticError):pass

def main():
    warnings.simplefilter("ignore")
    require(sha(HOME/"studies/FALSIFY.md")==read(OUT/"within.json")["contract"],"Missing contract")
    names=set();seen=set()
    def fingerprint(rows):return key(sorted(key(r)for r in rows))
    for n,_,rows in examples():
        names.add(norm(n));seen.add(fingerprint(rows))
    for root in (TEST,CROSS,LOCAL):
        pub=read(root/"visible.json")
        for i,r in read(root/("later.json"if root==LOCAL else "reserved.json")).items():
            names.add(norm(r["name"]))
            seen.add(fingerprint(pub[i]+r.get("later",r.get("rows"))))
    tables=defaultdict(lambda:defaultdict(dict));bad=set();stats=Counter()
    for ident,sig,args,out in extract():
        try:
            if not 1<=len(args)<=4:continue
            for v in [*args,out]:value(v)
            if len(canonical([args,out]))>1800:continue
            entry=tables[ident][sig]
            h=key(args)
            if h in entry and not same(entry[h][1],out):bad.add((ident,sig))
            entry[h]=[args,out]
        except (ValueError,TypeError,ArithmeticError):continue
    future={};public={}
    for ident,options in sorted(tables.items()):
        valid=[k for k in options if (ident,k)not in bad]
        if not valid:continue
        sig=min(valid,key=lambda k:(-len(options[k]),len(k),k))
        rows=list(options[sig].values())
        if len(rows)<4:continue
        h=fingerprint(rows)
        if h in seen:stats["dup"]+=1;continue
        seen.add(h)
        i=key([ident,sig]);rows.sort(key=lambda t:key(["recheck",i,t[0]]))
        public[i]=rows[:2]
        future[i]=dict(source=ident,fresh=norm(ident[2])not in names,check=rows[2:2+min(3,len(rows)-3)],
                       final=rows[2+min(3,len(rows)-3):])
        stats[ident[0]]+=1
    print(stats,seal(OUT/"challenge.json",dict(stats=stats,versions=PINS,files={r:sha(path(r))for r in PINS},
          script=sha(__file__),weights=sha(OUT/"within.json"),visible=seal(LOCAL/"challenge.json",public),
          future=seal(LOCAL/"verification.json",future))))
if __name__=="__main__":main()
