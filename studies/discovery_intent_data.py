"""Independent descriptions and calls from a pinned manual and literal test assertions."""
from .discovery_manual import *
from .discovery_data import unique
import ast,re,warnings
from collections import defaultdict,Counter

def source(i):return (LOCAL/("manual-"+str(i)+".txt")).read_text("utf8")
def documentation():
    sections=re.split(r"(?m)^\.\. method:: str\.(\w+)\([^\n]*\n",source(2))
    names={}
    for k,s in zip(sections[1::2],sections[2::2]):
        text=" ".join(s.strip().split("\n\n")[0].split())
        text=re.sub(r"\b"+re.escape(k)+r"\b","operation",text,flags=re.I)
        if len(text.split())>=3:names[k]=text[:450]
    return names

def examples():
    docs=documentation()
    calls=defaultdict(list)
    for i in [0,1]:
        for node in ast.walk(ast.parse(source(i))):
            if not (isinstance(node,ast.Call)and isinstance(node.func,ast.Attribute)and not node.keywords):continue
            try:
                if node.func.attr=="checkequal":
                    y,a,k,*args=map(ast.literal_eval,node.args)
                    xs=[a,*args]
                elif node.func.attr=="assertEqual"and len(node.args)==2:
                    v,w=node.args
                    if isinstance(w,ast.Call):v,w=w,v
                    if not (isinstance(v,ast.Call)and isinstance(v.func,ast.Attribute)and not v.keywords):continue
                    k=v.func.attr;y=ast.literal_eval(w)
                    xs=[ast.literal_eval(v.func.value),*map(ast.literal_eval,v.args)]
                else:continue
                if k not in docs or not all(type(t)is str for t in (y,*xs)):continue
                if any(0xd800<=ord(ch)<=0xdfff for t in (y,*xs)for ch in t):continue
                calls[k,len(xs)].append([xs,y])
            except (TypeError,ValueError,KeyError,IndexError,OverflowError):continue
    return docs,calls

def main():
    warnings.simplefilter("ignore")
    docs,calls=examples()
    blocks={key(q)for t in read(LOCAL/"fit.json").values()for q in t}
    visible={};held={};requests={};labels={}
    for (name,n),pairs in sorted(calls.items()):
        rows=[r for r in unique(pairs)if key(r)not in blocks]
        if len(rows)<2:continue
        i=key(["blind-requests",name,n]);rows.sort(key=lambda t:key(["intent-v1",i,t[0]]))
        visible[i]=rows[:1];held[i]=rows[1:];requests[i]=docs[name];labels[i]=name
    print(len(labels),len(set(labels.values())),sum(map(len,held.values())))
    print(seal(OUT/"manual.json",dict(files={f:sha(LOCAL/f"manual-{i}.txt")for i,f in enumerate(FILES)},
       version="v3.12.0",script=sha(__file__),visible=seal(LOCAL/"m-inputs.json",visible),
       held=seal(LOCAL/"m-held.json",held),requests=seal(LOCAL/"m-requests.json",requests),
       subjects=seal(LOCAL/"m-labels.json",labels))))
if __name__=="__main__":main()
