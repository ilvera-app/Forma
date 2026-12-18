from .discovery_predict import library
from .discovery_sources import *
from forma import experience_ops as e
from collections import Counter

def train():
    require(sha(OUT/"ledger.json")==read(OUT/"scores.json")["ledger"],"Missing grades")
    require(sha(LOCAL/"answers.json")==read(OUT/"freeze.json")["choices"],"Changed program")
    answers=read(LOCAL/"answers.json")
    public=read(LOCAL/"visible.json");hidden=read(LOCAL/"hidden.json")
    episodes=[]
    for r in read(OUT/"ledger.json"):
        if not r["passed"]["learn1200"]:continue
        i=r["id"]
        episodes.append((i,answers[i]["initial"]["ranked"][0]["parts"],public[i]+hidden[i]))
    bank,rules=e.learn(library(),episodes)
    print(Counter(r["origin"]for r in bank),[(r["shape"],r["seen"])for r in rules])
    print(seal(OUT/"experience.json",dict(contract=sha(HOME/"studies/DISCOVERY_TABLES.md"),
        script=sha(__file__),engine=sha(e.__file__),classroom=sha(OUT/"scores.json"),n=len(episodes),
        library=seal(LOCAL/"expanded.json",bank),rules=rules)))
if __name__=="__main__":train()
