"""Read bounded, ordinary Python routines from pinned public Git objects, without checkout."""
from __future__ import annotations

from collections import Counter
import os
from pathlib import Path
import re
import subprocess
import sys
import json
from contextlib import contextmanager

from forma.paths import STATE,HOME,read,sha,key,require,seal,atomic,digest,canonical
from forma.project import Project,File,sensible,relpath,SKIP

ROOT=STATE/"workshop"
REPORT=HOME/"results"/"workshop"
REPOS={
    "algorithms":("TheAlgorithms/Python","9059f70e80e3be3c987b9e7c20d63f5053b0d440","master","LICENSE.md"),
    "keon":("keon/algorithms","bd1d152f9ec7331c69be662831610b003b10fc7a","main","LICENSE"),
}
GROUPS=set(("array backtracking bit_manipulation boolean_algebra common compression conversions "
            "data_compression data_structures divide_and_conquer dynamic_programming fractals "
            "geodesy geometry graph graphs greedy greedy_methods heap knapsack linear_algebra "
            "linked_list map math maths matrix queue scheduling searches searching set sorting sorts "
            "stack streaming string strings tree tests").split())
SKIPPED=re.compile(r"network|cipher|crypt|secur|password|attack|server|socket|internet|protocol|"
                   r"token|traffic|email|address|file_|web|client|http|dhcp|external|hash|virus|"
                   r"malware|auth|ssh|penetrat|shell|_ip\b|key_exchange|radio|exploit|password|"
                   r"[_/]rsa\b|(?:^|_)url(?:_|\.)|(?:^|_)proxy(?:_|\.)",re.I)


def suitable(path):
    if not path.endswith(".py") or SKIPPED.search(path) or not path.isascii():return False
    if len(path)>255 or not all(sensible(t)and t not in SKIP for t in path.split("/")):return False
    pieces=path.removeprefix("algorithms/").split("/")
    return len(pieces)>1 and pieces[0]in GROUPS and not path.startswith(('",',".","/")) and not "\\"in path


def local(name,*args):
    require(name in REPOS,"Unknown archive")
    p=ROOT/"source"/(name+".git")
    return ["git","--no-pager","--no-optional-locks","--git-dir="+str(p.resolve()),
            "-c","core.fsmonitor=false","-c","log.showSignature=false","-c","core.quotepath=false",
            "-c","diff.external=",*args]


def git(name,*args):
    return subprocess.check_output(local(name,*args),timeout=180)


def obtain(name):
    repo,tip,branch,license_name=REPOS[name]
    d=ROOT/"source"/(name+".git")
    if not d.exists():
        d.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(["git","-c","credential.helper=","-c","http.followRedirects=false","clone","--bare",
                     "--depth=3200","--single-branch","--no-tags","--branch",branch,
                     "https://github.com/"+repo+".git",str(d)],check=True,timeout=300,
                     env={**os.environ,"GIT_TERMINAL_PROMPT":"0"})
    require(not d.is_symlink() and not os.path.isjunction(d),"Untrusted archive path")
    require(git(name,"rev-parse","--verify",tip+"^{commit}").decode().strip()==tip,"Missing commit")
    license_file=git(name,"show",tip+":"+license_name)
    require(b"MIT License"in license_file and b"Permission is hereby granted"in license_file,"Check license")
    atomic(ROOT/(name+".license.txt"),license_file)
    return digest(license_file)


@contextmanager
def objects(name):
    proc=subprocess.Popen(local(name,"cat-file","--batch"),stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def get(oid):
        require(bool(re.fullmatch(r"[a-f0-9]{40}",oid)),"Bad object")
        proc.stdin.write(oid.encode()+b"\n")
        proc.stdin.flush()
        ref,t,n=proc.stdout.readline().strip().split()
        require(ref.decode()==oid and t==b"blob"and int(n)<10*1024**2,"Unknown object")
        raw=proc.stdout.read(int(n))
        require(len(raw)==int(n) and proc.stdout.read(1)==b"\n","Short blob")
        return raw
    try:
        yield get
    finally:
        proc.stdin.close()
        proc.stdout.close()
        proc.wait(timeout=20)


def files(name,ref=None):
    ref=ref or REPOS[name][1]
    require(bool(re.fullmatch("[a-f0-9]{40}",ref)),"Bad ref")
    items={}
    excluded=Counter()
    for row in git(name,"ls-tree","--full-tree","-rz",ref).split(b"\0"):
        if not row:continue
        line,raw=row.split(b"\t",1)
        path=raw.decode("utf8","replace")
        mode,kind,oid=line.decode().split()
        if kind!="blob"or not mode.startswith("100"):excluded["nonfile"]+=1
        elif not path.endswith(".py"):excluded["not_python"]+=1
        elif not suitable(path):excluded["outside_categories"]+=1
        else:items[relpath(path)]=oid
    return items,dict(excluded)


def project(name,tree=None,source=None):
    if tree is None:tree=files(name)[0]
    with objects(name)as get:
        content={k:(source[k] if source and k in source else get(oid)) for k,oid in sorted(tree.items())}
    return Project.from_text(name,content)


def prepare(name):
    license_id=obtain(name)
    tree,dropped=files(name)
    version=project(name,tree)
    revision=dict(source=REPOS[name],script=sha(__file__),contract=sha(Path(__file__).with_name("WORKSHOP.md")),
                  license=license_id,scope=version.summary(),dropped=dropped,tree=tree)
    doc=seal(ROOT/(name+".json"),revision)
    print(name,version.summary(),dropped,doc,flush=True)


if __name__=="__main__":
    for name in sys.argv[1:]or REPOS:prepare(name)
