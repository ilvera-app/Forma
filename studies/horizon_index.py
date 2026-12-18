"""Read the Python portion of each pinned project. No checkout, imports, build hooks or judge data."""
from .horizon_issues import *
from forma.horizon_sense import encode_code,lex,CODE_WIDTH,pad
import sqlite3,os
import numpy as np


def write(meta):
    card=read(meta)
    repo=card["repo"]
    dest=LOCAL/(repo.split("/")[-1]+".db")
    path=dest.with_suffix(".z")
    require(sha(path)==card["sha"],"Changed base")
    if dest.exists():
        require(read(dest.with_suffix(".index.json"))["sha"]==sha(dest),"Changed store")
        return
    snapshots=json.loads(zlib.decompress(path.read_bytes()))
    lookup={}
    for files in snapshots.values():
        for name,h in files:lookup.setdefault(h,name)
    temp=dest.with_suffix(".building")
    require(not temp.exists(),"Partial index")
    con=sqlite3.connect(temp)
    stats=Counter()
    try:
        con.execute("create table sources (hash text primary key,code blob,words text,symbols text,vector blob)")
        for h,raw in bodies(repo,sorted(lookup)):
            try:text=raw.decode("utf8")
            except UnicodeError:continue
            syms=re.findall(r"^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)",text,re.M)
            bank=Counter(p for i in range(0,min(len(text),160000),4000) for p in lex(text[i:i+4000],700))
            words=" ".join(token for token,f in bank.most_common(600) for _ in range(min(f,8)))
            names=" ".join(syms[:200])
            arr=pad([encode_code(names,text)],CODE_WIDTH).astype("uint16").tobytes()
            con.execute("insert into sources values (?,?,?,?,?)",(h,zlib.compress(raw,1),words,names,arr))
            stats["stored"]+=1
            stats["bytes"]+=len(raw)
        con.commit()
    finally:con.close()
    temp.rename(dest)
    seal(dest.with_suffix(".index.json"),dict(source=sha(__file__),repo=repo,sha=sha(dest),stats=stats,expected=len(lookup)))
    print(repo,stats,flush=True)


def open_tree(repo):
    path=LOCAL/(repo.split("/")[-1]+".z")
    require(sha(path)==read(path.with_suffix(".tree.json"))["sha"],"Index mismatch")
    return json.loads(zlib.decompress(path.read_bytes()))


def open_db(repo):
    path=LOCAL/(repo.split("/")[-1]+".db")
    require(sha(path)==read(path.with_suffix(".index.json"))["sha"],"Changed source store")
    return sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)


if __name__=="__main__":
    for p in sorted(LOCAL.glob("*.tree.json"))[int(sys.argv[1])::2]:write(p)
