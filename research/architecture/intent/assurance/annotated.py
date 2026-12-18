"""Local Git tagger metadata. Observe raw objects and verify independently with Git formatting."""
from pathlib import Path
import sys,hashlib,random
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'goals'))
from project import git

def create(root):
    root.mkdir()
    git(root,'init','--quiet','-b','main')
    base=dict(file='src/size.py',body='return len(values)',reference='record size',person='rudy@example.invalid',instant='1690555301')
    alt=dict(file='src/mean.py',body='return sum(values)',reference='record mean',person='bailey@example.invalid',instant='1690555204')
    start=dict(file='draft/log.py',body='return log',reference='record log',person='sam@example.invalid',instant='1680401020')
    cal=[start]+[dict(start,**{k:v}) for k,v in alt.items()]
    rows=cal+[base]+[dict(base,**{k:v}) for k,v in alt.items()]+[base]
    order=list(range(13))
    random.Random(7731).shuffle(order)
    ids={}
    stream=[]
    for j,i in enumerate(order):
        r=rows[i]
        ids[i]='t'+str(100+j)
        marker=str(j+1)
        stream.append(f"""commit refs/heads/s{j}
mark :{marker}
committer Service <ci@example.invalid> {1700700000+j} +0000
data 4
work
M 100644 inline {r['file']}
data {len(r['body'])}
{r['body']}

tag {ids[i]}
from :{marker}
tagger Operator <{r['person']}> {r['instant']} +0000
data {len(r['reference'])}
{r['reference']}
""")
    git(root,'fast-import','--quiet',data=(''.join(stream)+'done\n').encode())
    git(root,'symbolic-ref','HEAD','refs/heads/s0')
    git(root,'fsck','--no-progress')
    return cal,base,ids

def view(root):
    rows={}
    for tag in git(root,'tag','--list').decode().splitlines():
        content=git(root,'cat-file','tag',tag).decode()
        headers,body=content.split('\n\n',1)
        fields=dict(line.split(' ',1) for line in headers.splitlines())
        who,when,zone=fields.pop('tagger').rsplit(' ',2)
        path=git(root,'ls-tree','-r','--name-only',fields['object']).decode().strip()
        fields.update(subject=body,identity=who.split('<')[1][:-1],time=when,zone=zone,path=path,
                      contents=git(root,'cat-file','blob',fields['object']+':'+path).decode())
        rows[tag]={hashlib.sha256(('opaque:'+k).encode()).hexdigest()[:16]:v for k,v in fields.items()}
    return rows

def native(root):
    fmt='%(refname:short)%00%(taggeremail)%00%(taggerdate:unix)%00%(subject)'
    rows={}
    for line in git(root,'for-each-ref','--format='+fmt,'refs/tags/').decode().splitlines():
        tag,email,stamp,subject=line.split('\0')
        file=git(root,'diff-tree','--root','-r','--no-commit-id','--name-only',tag+'^{}').decode().strip()
        rows[tag]=dict(person=email.strip('<>'),instant=stamp,reference=subject,file=file,
                       body=git(root,'show',tag+':'+file).decode())
    return rows
