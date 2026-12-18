"""Cross-process journal checks with changed evidence, a stale proposal and a protected file."""
from .carry_data import OUT,LOCAL
from forma import carry,carry_trial,unified
from forma.paths import *
import sys
def run():
    replay=read(OUT/"replay/ledger.json")
    sid=next(i for i,v in replay.items()if v["source"][-1]=="sum-of-all-subset-xor-totals")
    rows=read(LOCAL/"replay/visible-8.json")[sid]
    agent=unified.Student()
    store=LOCAL/"tests"
    token,state,_=carry_trial.resume(store,agent,sid,rows[:4])
    handle,final,old=carry_trial.resume(store,agent,sid,rows)
    require(key(final)==key(read(LOCAL/"replay/states-8.json")[sid]["retain"]["state"]),"History drift")
    require(final["parent"]==token,"Missing parent")
    text=carry.u.print_program(carry.c.Term.read(final["live"][0]),1)
    require(text==(HOME/"results/induce/subset_xor.py").read_text("utf8"),"Lost verified program")
    for identity,evidence in [(sid+"-other",rows),(sid,rows[::-1])]:
        try:carry.Journal(store,agent).advance(identity,evidence,token,"retain")
        except ValueError:pass
        else:raise AssertionError("Used stale evidence")
    failures={i:r for j in range(4)for i,r in read(OUT/f"stress-{j}.json")["records"].items()
             if r["group"]=="new"and r["before"]["retain"]and not r["after"]["retain"]}
    stress={i:r for j in range(4)for i,r in read(LOCAL/f"stress-{j}.json").items()}
    eight=read(LOCAL/"visible-8.json")
    states=read(LOCAL/"states-8.json")
    rejected=[]
    for i in failures:
        s=states[i]["retain"]["state"];term=carry.c.Term.read(s["live"][0])
        problem=carry.counterexample(term,stress[i]);require(problem is not None,"No counterexample")
        r=carry.step(agent,i,eight[i]+[stress[i][problem["index"]]],"retain",s)
        require(term.code not in r["state"]["live"]and any(e["term"]==term.identity for e in r["state"]["refuted"]),"Stale proposal")
        rejected.append(dict(task=i,reason=problem["cause"],survivors=len(r["state"]["live"])))
    print(rejected,seal(OUT/"smoke.json",dict(script=sha(__file__),cli=sha(carry_trial.__file__),checkpoint=handle,
          recovered=key(text),blocked=2,challenged=rejected)))
def project():
    root=HOME/"examples/ferry";query="Calculate the total charge for a wait at the given rate."
    first=carry_trial.run(root,query)
    second=carry_trial.run(root,query)
    protected=carry_trial.run(root,query,["ferry/fees.py"])
    require(second["checkpoint"]==first["checkpoint"]and second["resumed_observations"]==2,"Cache miss")
    require(second["status"]=="research preview"and second["check"]["ok"]and protected["status"]=="hold","Incorrect demo")
    print(second["function"],seal(OUT/"demo.json",dict(script=sha(__file__),resumed=second,protected=protected)))
if __name__=="__main__":run()if sys.argv[1]=="state"else project()
