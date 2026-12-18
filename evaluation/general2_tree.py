from .general2_sources import *
def tree(repo,commit):
    require(re.fullmatch("[a-f0-9]{40}",commit),"bad revision")
    paths={}
    for line in git(repo,["ls-tree","-r","-z",commit]).split(b"\0"):
        if not line:continue
        info,p=line.split(b"\t",1)
        mode,typ,h=info.decode().split()
        name=p.decode("utf8","replace")
        if typ=="blob" and mode!="120000"and re.fullmatch(r"[\w./ -]+\.py",name)and ".."not in name.split("/"):
            paths[name]=h
    return paths
def bodies(repo,oids):
    if not oids:return
    payload=git(repo,["cat-file","--batch"],("\n".join(oids)+"\n").encode())
    i=0
    for oid in oids:
        j=payload.index(b"\n",i)
        h,typ,n=payload[i:j].decode().split()
        require(h==oid and typ=="blob","bad object")
        v=payload[j+1:j+1+int(n)]
        i=j+2+int(n)
        if len(v)>1250000 or b"\0"in v:continue
        try:yield oid,v.decode("utf-8-sig")
        except UnicodeError:continue

def snapshot(repo,commit):
    paths=tree(repo,commit)
    objs=dict(bodies(repo,sorted(set(paths.values()))))
    return {p:objs[h]for p,h in paths.items()if h in objs}

