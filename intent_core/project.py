"""Repository content storage. Only the owner passes revisions to the sandbox."""
from .sources import *
import ast,zlib,functools

@functools.lru_cache(maxsize=3)
def bank(folder,repo,receipt):
    path=folder/(slug(repo)+".z")
    require(sha(path)==receipt,"Source changed")
    return json.loads(zlib.decompress(path.read_bytes()))


def tree(row,folder,receipt):
    d=bank(folder,row["repo"],receipt)
    return {p:d["objects"][h]for p,h in d["maps"][row["uid"]].items()if h in d["objects"]}


def modules(files):
    out={}
    for path,s in sorted(files.items(),key=lambda x:(x[0].count("/"),x[0])):
        p=path.removeprefix("src/").removesuffix(".py").split("/")
        if not all(x.isidentifier()for x in p):continue
        if any(x.lower().startswith(("test","bench","doc","example","contrib","script","fixture","vendor","build"))for x in p):continue
        if p[0]in {"setup","conftest","conf","manage","noxfile","tasks"}:continue
        package=p[-1]=="__init__"
        if package:p=p[:-1]
        if not p:continue
        name=".".join(p)
        out.setdefault(name,(path,package))
    return out


def roots(mapping):
    return {n for n in mapping if "."not in n}


def corpus(tag):
    data=read(STORE/"public"/(tag+".json"))
    pin=read(OUT/(tag+"-data.json"))
    require(key(data)==pin["public"],"Changed issues")
    return data,pin
