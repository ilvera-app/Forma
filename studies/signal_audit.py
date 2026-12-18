"""Independent interpreter for learned memories. Private generator labels are opened only after freeze."""
from collections import Counter,deque
from itertools import product
import json,zlib,random
from forma.paths import *
from forma import dynamics as d
from . import signal_owner as owner
OUT=owner.OUT


def private(i,env):
    # Reconstruct the physical switch in the sealed owner, checking every edge.
    require(60<=i<80,"Outside private group")
    rng=random.Random(647918567+i)
    a,b=[rng.randint(5,7) for _ in range(2)]
    def side(n):
        visible=[i%2 for i in range(n)]
        rng.shuffle(visible)
        cycle=rng.randrange(3)
        ordinary=[tuple((q+1)%n if j==cycle else rng.randrange(n) for j in range(3)) for q in range(n)]
        changed=set(rng.sample(range(3),rng.randint(1,3)))
        modified=[tuple(rng.randrange(n) if j in changed else r for j,r in enumerate(row)) for row in ordinary]
        return visible,ordinary,modified
    x,left,_=side(a)
    y,r0,r1=side(b)
    v=x.copy()
    for q in rng.sample(range(a),rng.randint(1,2)):v[q]^=1
    display=rng.sample(range(4),4)
    signal=[v[q//b] for q in range(len(env))]
    for q in range(len(env)):
        u,w=divmod(q,b)
        require(env.output[q]==display[x[u]+2*y[w]],"Display mismatch")
        for j in range(3):
            require(env.transitions[q][j]==left[u][j]*b+(r1 if signal[q] else r0)[w][j],"Signal mismatch")
    return signal


def compile_program(program):
    driver,consumer=program
    rules=[{(q,y,a):z for q,y,a,z in p["rules"]} for p in program]
    switch=consumer["signal"]
    states=[(0,0)]
    index={states[0]:0}
    out,table=[],[]
    for state in states:
        bits=[int(q>=p["shape"][0]) for q,p in zip(state,program)]
        symbol=next(y for y in range(4) if all(p["cut"][y]==b for p,b in zip(program,bits)))
        second=symbol if not switch else [y for y in range(4) if consumer["cut"][y]==bits[1]][switch[state[0]]]
        out.append(symbol)
        row=[]
        for a in range(3):
            nxt=(rules[0][state[0],symbol,a],rules[1][state[1],second,a])
            if nxt not in index:
                index[nxt]=len(states)
                states.append(nxt)
            row.append(index[nxt])
        table.append(tuple(row))
    return d.Dynamics(tuple(out),tuple(table)),states


def compare(m,p,states=None,program=None,signal=None):
    if p is None:return False,False
    pending=deque([(0,0)])
    seen=set(pending)
    polarities=set()
    agree=True
    for_signal=program and program[1]["signal"] if signal else None
    while pending:
        q,r=pending.popleft()
        if m.output[q]!=p.output[r]:agree=False
        if for_signal:polarities.add(signal[q]^for_signal[states[r][0]])
        for i,j in zip(m.transitions[q],p.transitions[r],strict=True):
            if (i,j) not in seen:
                pending.append((i,j))
                seen.add((i,j))
    return agree,len(polarities)==1


def witness(packet,m,p,states):
    # Look only among measurements the student actually acquired.
    program=packet["program"]
    switch=program[1]["signal"]
    if not switch:return None
    logged={tuple(x):y for x,y in packet["records"]}
    pairs={}
    for x in sorted(logged,key=lambda t:(len(t),t)):
        q=p.advance(x)
        u,v=states[q]
        for a in range(3):
            end=x+(a,)
            if end not in logged:continue
            observation=logged[end]
            idx=(logged[x],v,a)
            bit=switch[u]
            y=pairs.get((idx,1-bit))
            if y:
                z,response=y
                if program[1]["cut"][response]!=program[1]["cut"][observation]:
                    require(m.forecast(z)==m.forecast(x) and m.forecast(z+(a,))!=m.forecast(end),"False pair")
                    return dict(left=z,right=x,display=logged[x],action=a,after=[response,observation],
                                signal=[1-bit,bit],consumer_state=v)
            pairs[idx,bit]=(x,observation)


def main():
    before=read(OUT/"before.json")
    lock=read(OUT/"lock.json")
    require(before["sources"]==lock["sources"]==owner.sources(),"Source changed")
    scores=read(OUT/"scores.json")
    results={}
    for i in range(100):
        h=lock["archives"][str(i)]
        path=OUT/f"{i:02}.z"
        require(sha(path)==h and key(owner.grade(i,h))==key(scores[i]),"Score changed")
        rows=json.loads(zlib.decompress(path.read_bytes()))
        m=owner.device(i)
        signal=private(i,m) if 60<=i<80 else None
        for arm in owner.ARMS:
            k=rows[arm]["packet"]
            require(len({tuple(x)for x,y in k["records"]})==len(k["records"])==k["added"]<=384 and
                   sum(len(x)for x,y in k["records"])==k["steps"]<=2000,"Incorrect effort")
            p=d.Dynamics.restore(k["model"]) if k["model"] else None
            program=k.get("program")
            states=None
            if program:
                other,states=compile_program(program)
                require(p==other,"Compiled graph mismatch")
            exact,match=compare(m,p,states,program,signal)
            require(exact==scores[i]["rows"][arm]["exact"],"Exactness mismatch")
            if arm=="signal":
                pair=witness(k,m,p,states) if program and not k["conflicts"] else None
                results[str(i)]=dict(exact=exact,physical_match=match,contrast=pair)
    totals=read(OUT/"summary.json")["all"]
    for arm in owner.ARMS:
        amounts=Counter()
        for row in scores:
            amounts.update({k:v for k,v in row["rows"][arm].items() if type(v)==int})
        require(amounts==totals[arm],"Invalid aggregate")
    seal(OUT/"audit.json",dict(script=sha(__file__),archives=100,conditions=700,receipts=results,
                       scores=sha(OUT/"scores.json"),summary=sha(OUT/"summary.json")))
    private_rows=[results[str(i)] for i in range(60,80)]
    print("Physical match",sum(v["physical_match"] for v in private_rows),"measured contrasts",
          sum(bool(v["contrast"]) for v in private_rows),"both and exact",
          sum(bool(v["physical_match"] and v["contrast"] and v["exact"]) for v in private_rows))

if __name__=="__main__":main()
