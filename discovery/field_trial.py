"""Time-ordered local learning. No messages from the grader until all proposals are locked."""
from .field_think import *
ARMS=["online","cold","frozen"]
WARM=30
LIMIT=48
def fingerprint():
    return {f.name:sha(f)for f in sorted((HOME/"discovery").glob("field_*.py"))if f.stem in
        ["field_trial","field_read","field_think","field_checks","field_edits","field_lab","field_intake"]}

def protocol():
    inputs={}
    for i in range(len(tasks())):
        for folder in ("observations","episodes"):
            k=f"{folder}/{i:04}.json"
            inputs[k]=sha(BASE/k)
    return seal(OUT/"protocol.json",dict(files=fingerprint(),public=sha(BASE/"public/issues.json"),
            wheels={p.name:sha(p)for p in (BASE/"wheels").glob("*.whl")if not p.name.startswith("inflect-")},
            inputs=inputs,arms=ARMS,warm=WARM,limit=LIMIT,goal="One patch. Score all after warmup. Developer agreement on original report and independent new passing claims separately. No developer code in learning."))

def main():
    warnings.simplefilter("ignore")
    pin=protocol()
    state=empty()
    frozen=empty()
    records=[]
    for i,row in enumerate(tasks()):
        packet=base(i)
        if i==WARM:frozen=copy.deepcopy(state)
        f=BASE/"proposals"/f"{i:04}.json"
        before=key(state)
        if not f.exists():
            seen={}
            answers={}
            if packet["sample"]:files=project(row)
            else:files={}
            for arm,mem in zip(ARMS,[state,empty(),frozen if i>=WARM else state]):
                ranked=rank_edits(i,files,packet,mem)[:LIMIT]
                answers[arm]=choose(files,packet,ranked,seen)
            seal(f,dict(uid=row["uid"],before=before,answers=answers,pin=pin))
        current=read(f)
        require(current["before"]==before and pin==current["pin"],"noncausal memory")
        state=update(state,packet,current["answers"]["online"]["trace"])
        seal(BASE/"memory"/f"{i:04}.json",state)
        records.append(dict(uid=row["uid"],prediction=sha(f),memory=key(state)))
        if packet["sample"]:print(i,[len(a['trace'])for a in current["answers"].values()],[bool(a["proposal"])for a in current["answers"].values()],flush=True)
    seal(OUT/"lock.json",records)
if __name__=="__main__":main()
