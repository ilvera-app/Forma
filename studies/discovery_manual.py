from .discovery_sources import *
FILES=["Lib/test/string_tests.py","Lib/test/test_unicode.py","Doc/library/stdtypes.rst"]
def fetch(i):
    url="https://raw.githubusercontent.com/python/cpython/v3.12.0/"+FILES[i]
    p=LOCAL/("manual-"+str(i)+".txt")
    if not p.exists():
        data=urllib.request.urlopen(url,timeout=25).read(1500001)
        require(len(data)<=1500000,"Large source")
        atomic(p,data)
    print(i,sha(p))
if __name__=="__main__":fetch(int(sys.argv[1]))
