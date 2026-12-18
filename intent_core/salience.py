"""Independent check of learned attention. No fixed sources or test text in the ranker."""
from .sources import *
from .project import corpus
from .prior import predict,CALL,WORDS
from collections import Counter,defaultdict


def rank(tag="holdout"):
    data,p=corpus(tag)
    answers=[]
    for r in data:
        prior=predict(r["brief"])
        count=Counter(CALL.findall(r["brief"]))
        candidates=list(prior)
        answers.append(dict(uid=r["uid"],first=candidates,frequent=sorted(candidates,key=lambda s:-count[s]),
            learned=sorted(candidates,key=lambda s:-prior[s])))
    seal(STORE/tag/"names.json",answers)
    seal(OUT/tag/"name-lock.json",dict(source=sha(__file__),n=len(answers),prior=sha(STORE/"prior.json"),file=sha(STORE/tag/"names.json")))


def diff(row):
    raw=git(row["repo"],["diff","--no-ext-diff","--no-textconv","-U0",row["base"],row["fixed"],"--","*.py"]).decode("utf8","replace")
    names=set()
    target=False
    for line in raw.splitlines():
        if line.startswith("diff --git "):target=False
        elif line.startswith("+++ b/"):target=bool(re.search(r"(?:^|/)(?:test[^/]*|[^/]*_test\.py)(?:/|$)",line[6:].lower()))
        elif target and line.startswith("+")and not line[1:].strip().startswith("#"):names.update(WORDS.findall(line[1:]))
    return names


def grade(tag="holdout"):
    pin=read(OUT/tag/"name-lock.json")
    require(pin["source"]==sha(__file__)and pin["file"]==sha(STORE/tag/"names.json"),"Changed ranking")
    require((OUT/tag/"answers.json").exists(),"Wait for sealed primary predictions")
    answers=read(STORE/tag/"names.json")
    reference=read(STORE/"judge"/(tag+".json"))
    counts=Counter()
    ledger=[]
    with concurrent.futures.ThreadPoolExecutor(4)as pool:
        for response,ref,names in zip(answers,reference,pool.map(diff,reference),strict=True):
            require(response["uid"]==ref["uid"],"Wrong reference")
            v=Counter(total=1,mentions=int(bool(response["first"])),tests=int(bool(names)),
                      eligible=int(bool(set(response["first"])&names)))
            for arm in ("learned","first","frequent"):
                for k in (1,3):v[arm+str(k)]=int(bool(set(response[arm][:k])&names))
            counts.update(v)
            ledger.append(dict(uid=response["uid"],counts=v))
    seal(OUT/tag/"salience.json",dict(lock=sha(OUT/tag/"name-lock.json"),totals=counts,ledger=ledger))
    print(counts)


if __name__=="__main__":
    if sys.argv[1]=="rank":rank()
    elif sys.argv[1]=="grade":grade()
