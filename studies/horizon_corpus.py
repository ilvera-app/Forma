from .horizon_sources import ROOT
from forma.paths import *
import urllib.request,sys

FILES=dict(train=("ad9e3a4ab10c2c1d8926d2b26ca2bfcc3aadda1477ba29a933391f93806b9fed",521785752),
           validation=("22eaacb46ed7e74d582409b85692ef63f5a43e99f9395c2eb736b5c8451422bb",30742555),
           test=("3167e79ee7f081d825bf97b96d3a6b2d96428b00f6a98125be943384d8afae5f",28744352))
CORPUS=ROOT/"corpus"


def fetch(part):
    expected,size=FILES[part]
    CORPUS.mkdir(exist_ok=True,parents=True)
    file=CORPUS/(part+".parquet")
    url="https://huggingface.co/datasets/code-search-net/code_search_net/resolve/main/python/"+part+"-00000-of-00001.parquet"
    if not file.exists():
        with urllib.request.urlopen(url,timeout=120)as r:
            with file.with_suffix(".partial").open("wb")as f:
                while True:
                    data=r.read(1024*1024)
                    if not data:break
                    f.write(data)
                    require(f.tell()<=size,"Oversize source")
        require(sha(file.with_suffix(".partial"))==expected,"Corrupt source")
        file.with_suffix(".partial").rename(file)
    require(sha(file)==expected,"Archive changed")
    print(part,sha(file))
    seal(CORPUS/(part+".json"),dict(url=url,hash=expected,bytes=size))


if __name__=="__main__":fetch(sys.argv[1])
