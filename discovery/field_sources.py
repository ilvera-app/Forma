"""Acquire bare snapshots. Do not check out or execute project code on the host."""
from forma.paths import *
import subprocess,concurrent.futures,urllib.request,sys,re
BASE=STATE/"field"
OUT=HOME/"results/field"
REPOS=['savoirfairelinux/num2words', 'jpvanhal/inflection', 'dgilland/pydash', 'wroberts/pytimeparse', 'vaab/colour', 'gweis/isodate', 'arthurdejong/python-stdnum', 'un33k/python-slugify', 'jaraco/inflect', 'carpedm20/emoji', 'arrow-py/arrow', 'pytoolz/toolz', 'jazzband/prettytable', 'matthewwithanm/python-markdownify', 'sdispater/pendulum', 'azaitsev/millify']
def folder(repo):
    require(repo in REPOS,"repository")
    return BASE/"git"/(repo.replace("/","_")+".git")
def git(repo,args,stdin=None):
    return subprocess.run(["git","-C",str(folder(repo)),*args],capture_output=True,check=True,input=stdin,timeout=60).stdout
def acquire(repo):
    dest=folder(repo)
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        p=subprocess.run(["git","-c","credential.interactive=never","clone","--bare","--single-branch","-q","--no-tags",
                    "https://github.com/"+repo+".git",str(dest)],env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GCM_INTERACTIVE="Never"),
                    capture_output=True,timeout=140)
        if p.returncode:return print(repo,p.returncode,flush=True)
    print(repo,git(repo,["rev-list","--count","HEAD"]).strip(),flush=True)
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(5)as pool:list(pool.map(acquire,REPOS))
