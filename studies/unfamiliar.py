from forma.paths import *
import os,ast,zipfile,io,sys,re,collections,urllib.request
from forma.concepts import value
from concurrent.futures import ThreadPoolExecutor
PINS={"dgilland/pydash":"7e23b4aa7704a569f30270c093ebd11090f17f71","pytoolz/toolz":"451af60dec590a6010e2babdbf391ea8f815122f","mahmoud/boltons":"d31d821d56c8f7756af9c30a864077f2e5855321","more-itertools/more-itertools":"a54fa18cd4c8be04382216eb026ec686fda69e3d","Suor/funcy":"5c7f52591297cc9534d9a1491db5943c46832325","uchicago-cs/python-practice-problems":"f16cf7659915d5920b79084a67ad043c88b57c1c"}
root=STATE/"unfamiliar"
def get(repo):
    f=root/"inert"/(repo.split("/")[-1]+".zip")
    if not f.exists():
        r=urllib.request.urlopen("https://codeload.github.com/"+repo+"/zip/"+PINS[repo],timeout=35)
        raw=r.read(12000000)
        require(len(raw)<12000000,"Large archive")
        atomic(f,raw)
    return f
def texts(repo):
    with zipfile.ZipFile(get(repo))as z:
        for i in z.infolist():
            if i.filename.endswith(".py")and i.file_size<500000:
                yield i.filename.split("/",1)[1],z.read(i).decode("utf8","replace")
def counts(repo):
    try:
        blobs=list(texts(repo))
        ex=sum(len(re.findall(r">>> ",s))for _,s in blobs)
        print(repo,len(blobs),ex,sha(get(repo))[:10])
    except Exception as e: print(repo,e)
if __name__=="__main__":
    with ThreadPoolExecutor(5)as pool:list(pool.map(counts,PINS))
