"""Holdout repositories. No checkout. Never execute harvested code on the host."""
from forma.paths import *
import subprocess,concurrent.futures,sys,re
P=STATE/"growth-v1"
D=HOME/"results/growth-v1"
REPOS=["more-itertools/more-itertools","python-humanize/humanize","mahmoud/boltons","pypa/packaging","python-semver/python-semver","python-attrs/attrs","python-babel/babel","pallets/markupsafe"]
def folder(repo):
    require(repo in REPOS,"repository")
    return P/"git"/(repo.replace("/","_")+".git")
def git(repo,args,stdin=None):
    return subprocess.run(["git","-C",str(folder(repo)),*args],capture_output=True,check=True,input=stdin,timeout=60).stdout
def acquire(repo):
    dest=folder(repo)
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        p=subprocess.run(["git","-c","credential.interactive=never","clone","--bare","--single-branch","-q","--no-tags","--depth=900",
                    "https://github.com/"+repo+".git",str(dest)],env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GCM_INTERACTIVE="Never"),
                    capture_output=True,timeout=160)
        if p.returncode:return print(repo,p.returncode,p.stderr[:120],flush=True)
    print(repo,git(repo,["rev-list","--count","HEAD"]).strip(),flush=True)
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(acquire,REPOS))
