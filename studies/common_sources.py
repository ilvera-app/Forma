"""Fetch public archives as inert data. No repository imports or execution."""
import urllib.request,zipfile,sys,re
from forma.paths import *
LOCAL=STATE/"common"
OUT=HOME/"results/induce"
REPOS=["neenza/leetcode-problems","michael-bateman/python-codingbat","jhonnyisaacc/codingbat-python-solutions","liam-m/CodingBat-Python-Golf","in6days/CodingBat-Python-Solutions","PeterHinge/CodingBat-Python-exercises","bliiir/codingbat"]
def path(i):return LOCAL/f"source-{i}.zip"
def fetch(i):
    f=path(i)
    if not f.exists():
        with urllib.request.urlopen("https://codeload.github.com/"+REPOS[i]+"/zip/HEAD",timeout=35)as reply:
            raw=reply.read(45000001)
        require(len(raw)<=45000000,"Large input")
        atomic(f,raw)
    with zipfile.ZipFile(f)as z:
        files=[s for s in z.namelist()if s.endswith((".py",".txt",".md",".json"))]
        counts=[sum(z.read(f).count(token)for f in files)for token in [b"assert",b">>>",b"==",b"\xe2\x86\x92",b"->"]]if i else []
        print(i,repr(z.comment),len(files),counts,[f.split("/")[-1]for f in files[:3]])
if __name__=="__main__":fetch(int(sys.argv[1]))
