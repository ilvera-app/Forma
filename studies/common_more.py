"""Inert reference material for residual tests only."""
from .common_sources import *
MORE=["kamyu104/LeetCode-Solutions","walkccc/LeetCode"]
def archive(i):return LOCAL/f"references-{i}.zip"
def fetch_more(i):
    f=archive(i)
    if not f.exists():
        with urllib.request.urlopen("https://codeload.github.com/"+MORE[i]+"/zip/HEAD",timeout=60)as reply:
            raw=reply.read(65000001)
        require(len(raw)<=65000000,"Archive too large")
        atomic(f,raw)
    with zipfile.ZipFile(f)as z:
        files=[s for s in z.namelist()if s.endswith(".py")]
        print(i,repr(z.comment),len(files),files[:2])
if __name__=="__main__":fetch_more(int(sys.argv[1]))
