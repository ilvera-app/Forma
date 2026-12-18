"""Fresh disposable Git project. Only fixture plumbing knows the repository format."""
import hashlib,subprocess,re,os
from pathlib import Path

def git(root,*args,data=None):
    env=dict(os.environ,GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_OPTIONAL_LOCKS='0')
    return subprocess.check_output(['git','-C',root,*args],input=data,env=env)

def create(root):
    git(root,'init','--quiet','-b','main')
    base=dict(file='report.py',body='def total(xs): return sum(xs)',person='owner@example.invalid',
              instant='1710000000',reference='release 24')
    alt=dict(file='render.py',body='def total(xs): return len(xs)',person='peer@example.invalid',
             instant='1710000600',reference='release 25')
    training=dict(file='counter.py',body='count = 1',person='trainer@example.invalid',
                  instant='1700000000',reference='setup')
    calibration=[training]+[dict(training,**{k:v}) for k,v in alt.items()]
    trials=[base]+[dict(base,**{k:v}) for k,v in alt.items()]+[base]
    packet=[]
    for i,card in enumerate(calibration+trials):
        message=card['reference']
        content=card['body']
        packet.append(f"""commit refs/heads/c{i}
author Developer <{card['person']}> {card['instant']} +0000
committer Build <owner@example.invalid> {1720000000+i} +0000
data {len(message)}
{message}
M 100644 inline {card['file']}
data {len(content)}
{content}

""")
    git(root,'fast-import','--quiet',data=(''.join(packet)+'done\n').encode())
    git(root,'symbolic-ref','HEAD','refs/heads/c6')
    refs=git(root,'for-each-ref','--format=%(refname:short) %(objectname)','refs/heads').decode().splitlines()
    ids={int(line.split()[0][1:]):line.split()[1] for line in refs}
    assert len(set(ids.values()))==13
    git(root,'fsck','--no-progress')
    return calibration,base,ids

def opaque(key):
    return hashlib.sha256(('goal-view:'+key).encode()).hexdigest()[:16]

def read(root,ids):
    rows={}
    for oid in ids.values():
        log=git(root,'cat-file','commit',oid).decode()
        headers,body=log.split('\n\n',1)
        fields={'subject':body}
        for header in headers.splitlines():
            k,v=header.split(' ',1)
            if k in ('author','committer'):
                parts=re.fullmatch(r'(.*) <(.*)> (\d+) (.*)',v).groups()
                fields.update({k+str(j):part for j,part in enumerate(parts)})
            else:fields[k]=v
        path=git(root,'ls-tree','--name-only',oid).decode().strip()
        fields.update(path=path,content=git(root,'cat-file','blob',oid+':'+path).decode())
        rows[oid]={opaque(k):fields[k] for k in sorted(fields,key=opaque)}
    return rows

def native(root,oid):
    # Independent pretty printer and path read. Never used by inference.
    email,stamp,msg=git(root,'show','-s','--format=%ae%x00%at%x00%s',oid).decode().rstrip().split('\0')
    path=git(root,'diff-tree','--root','--no-commit-id','--name-only','-r',oid).decode().strip()
    body=git(root,'show',oid+':'+path).decode()
    return dict(person=email,instant=stamp,reference=msg,file=path,body=body)
