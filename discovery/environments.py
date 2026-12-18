"""Independent counterfactual tables. All APIs run normally, without library patches or model feedback."""
from forma.paths import *
import re,random,itertools,collections,sys,ast,html,io,csv,json,textwrap,shlex,pprint
import urllib.parse,unicodedata,difflib,base64,os,posixpath,inspect
from email.header import Header

OUT=HOME/"results/intervention"
DATA=STATE/"intervention"
TRAIN=("wrap","html","csv","shlex","prefix","pprint","ndiff","capwords")
TEST=("quote","path","json","header","sort","normalize","regex","dedent")
PROJECTS=("markdown","sqlparse")
SEEDS=("Water falling gently over quiet stone","Things the river knows at dusk",
       "North and south meet on the narrow road","From the city to the open fields",
       "When the windows open let the sunlight in","Light and shade along the forest floor",
       "Across the sky the birds return home","Every night a little further from here",
       "We gather in the garden after dark","Long shadows stretch across the silent lake",
       "People walking on the path from work","Between old pages lies a small blue card",
       "Once the train departs the station empties","Evening breezes shift the leaves above",
       "There is a place for everything here","Seven boats approach the east bank")
WIDTH=8


def prepared(domain,j):
    rng=random.Random(int(key(["v1-setup",domain,j])[:15],16))
    words=SEEDS[j%len(SEEDS)].split()
    if domain=="sqlparse":
        raw="select "+", ".join(words[:3])+" from "+words[3]+" where "+words[4]+" = 12 and "+words[5]+" is not null;"
    elif domain=="markdown":raw=("# "if j%2 else "- ")+words[0]+" "+words[1]+"\n\n"+" ".join(words[2:])+" *"+words[-1]+"*"
    elif domain=="path":raw="/".join(words)
    elif domain=="dedent":raw="    "+" \n    ".join(words)
    else:raw=" ".join(words)
    marks=sorted(rng.sample(range(1,len(raw)-1),WIDTH))
    rng.shuffle(marks)
    options=["'","/"," ","  ","#","_","\n","!","é","<",">","-","&","*","\"","0","_",",","\\","\t","a","X","...","e\u0301"]
    if domain=="path":options+=["/../","/./","//"]*6
    if domain=="markdown":options+=["*","**","_","<em>","[","]","~","  \n","\n\n","# ","\u0060"]*4
    if domain=="sqlparse":options+=["--"," ","-","/*","*/","'","(",")",";","\n"]*4
    if domain=="dedent":options+=["\n","\n "," "] *4
    alphabet=[rng.choice(options)for _ in range(WIDTH)]
    edits=[]
    for i,token in zip(marks,alphabet):
        n=int(rng.random()<.35)
        if raw[i:i+n]==token:token=token+token
        edits.append((i,n,token))
    return raw,edits


def inputs(name,j):
    raw,edits=prepared(name,j)
    def build(x):
        s=raw
        for pos,n,v in sorted([a for i,a in enumerate(edits)if (x>>i)&1],reverse=True):
            s=s[:pos]+v+s[pos+n:]
        return s
    return [build(x)for x in range(1<<WIDTH)]


def execute(name,j,s):
    if name=="wrap":return textwrap.fill(s,12+j%9)
    if name=="html":return html.escape(s)
    if name=="csv":
        out=io.StringIO()
        csv.writer(out).writerow(s.split(" "))
        return out.getvalue()
    if name=="shlex":return shlex.join(s.split(" "))
    if name=="prefix":return posixpath.commonprefix([s,SEEDS[j]])
    if name=="pprint":return pprint.pformat(s.split(),width=19+j)
    if name=="ndiff":return "\n".join(difflib.ndiff(SEEDS[j].split(),s.split()))
    if name=="capwords":
        import string
        return string.capwords(s)
    if name=="quote":return urllib.parse.quote_plus(s)
    if name=="path":return posixpath.normpath(s)
    if name=="json":return json.dumps(s.split(" "),ensure_ascii=True,indent=1)
    if name=="header":return Header(s,charset="utf-8",maxlinelen=40+j).encode()
    if name=="sort":return " ".join(sorted(s.split(),key=str.lower))
    if name=="normalize":return unicodedata.normalize("NFC",s)
    if name=="regex":return re.escape(s)
    if name=="dedent":return textwrap.dedent(s)
    raise ValueError(name)


def pack(tag):
    rows=[]
    for name in TRAIN if tag=="train"else TEST:
        for j in range(len(SEEDS)):
            ins=inputs(name,j)
            answers=[]
            for x in ins:
                try:y=execute(name,j,x)
                except (ValueError,TypeError,UnicodeError,OverflowError)as e:y="exception:"+type(e).__name__
                answers.append(y)
            rows.append(dict(group=name,id=j,out=answers,input_hash=key(ins),distinct=len(set(answers))))
    path=DATA/(tag+".json")
    seal(path,rows)
    seal(OUT/(tag+"-data.json"),dict(source=sha(__file__),n=len(rows),groups=sorted(set(r["group"]for r in rows)),
         table=sha(path),python=sys.version,inputs=len(rows)*(1<<WIDTH)))
    print(tag,len(rows))


def project_run(name):
    """Use one pinned base revision per package, chosen without observing any output."""
    from intent_core.project import corpus,tree,STORE
    from intent_core.guest import run
    d,p=corpus("holdout")
    row=min((r for r in d if r["repo"].split("/")[-1].lower()==name),key=lambda r:key(r["base"]))
    files=tree(row,STORE/"public",p["stores"][row["repo"]][0])
    rows=[]
    for j in range(12):
        cases=inputs(name,j)
        samples=[]
        for x in cases:
            expr=f"markdown.markdown({x!r})" if name=="markdown"else f"sqlparse.format({x!r},keyword_case='upper',reindent=True)"
            samples.append(dict(setup="import "+name,expr=expr))
        def evaluate(s):
            vals,reason=run(files,s)
            if reason!="ok":
                if len(s)<=4:raise RuntimeError(reason)
                m=len(s)//2
                return evaluate(s[:m])+evaluate(s[m:])
            return vals
        replies=evaluate(samples)
        require(len(replies)==len(cases),"Dropped observation")
        require(all(r["phase"]in ("value","observe")and r["hit"]for r in replies),"Unsupported project")
        ans=[v["display"]if v["phase"]=="value"else "exception:"+v["error"]for v in replies]
        rows.append(dict(group=name,id=j,out=ans,input_hash=key(cases),distinct=len(set(ans))))
        print(name,j,flush=True)
    file=DATA/(name+".json")
    seal(file,rows)
    seal(OUT/(name+"-data.json"),dict(source=sha(__file__),n=len(rows),groups=[name],table=sha(file),
          commit=row["base"],repo=row["repo"],inputs=len(rows)*(1<<WIDTH)))


if __name__=="__main__":
    tag=sys.argv[1]
    if tag in PROJECTS:project_run(tag)
    else:pack(tag)
