"""Build the offline tour viewer using only a locally generated exercise."""
from __future__ import annotations

import base64
import os
from pathlib import Path
from urllib.parse import quote

from .paths import HOME, canonical, digest, key, read, require, atomic, sha
from .targets import Binary
from .proof import wasm_expression
from .concepts import INT
from .world import Scene

TEMPLATE = Path(__file__).with_name("guide.html")


def programs(s):
    chosen=s["decision"]["chosen"]
    return {t["name"]:dict(program=t["program"].strip(),relation=t["relation"],role=t["role"])
            for t in chosen["targets"]}


def database(t):
    return dict(status=t["decision"]["status"],states=[v["states"] for v in t["acquisition"]["models"]],
          count=t["acquisition"]["queries"],challenges=len(t["acquisition"]["counterexamples"]),
          actions=t["actions"],responses=t["signals"],traces=t["tests"],
          scores={k:v["matches"] for k,v in t["checks"].items() if k in ("new","first","previous")},
          n=t["checks"]["new"]["tested"])


def gallery(base,cover):
    if not cover:return None
    data=[]
    for i,r in enumerate(cover["observations"]):
        entry=r["observed"]
        options=entry["design"]
        data.append(dict(art=options["art"],layout=options["layout"],serif=options["serif"],
                dark=options["dark"],eligible=entry["within_bounds"],score=cover["assessment"]["estimate"][i],
                disagreement=cover["assessment"]["disagreement"][i],
                contrast=min(min(v["metrics"]["contrast"])for v in entry["observations"])))
    return dict(default=cover["decision"]["own"],recommendation=cover["decision"]["selected"],
            alternate=base["direction"]["decision"]["selected"],again=base["expire"]["decision"]["selected"],
            items=data,views=len(cover["assessment"]["mass"]))



def warehouse(label="linked"):
    """Read two measured state machines. Keep this study separate from the ferry exercise."""
    import json
    from .concepts import Term
    from .motion import unpack
    from .paths import component_name
    folder=HOME/"results"/"warehouse"/component_name(label)
    if not (folder/"result.json").exists():return None
    r=read(folder/"result.json")
    f=folder/"proposals.json"
    require(sha(f)==r["proposal"],"Different stock study")
    q=read(f)
    cases=q["cases"]
    receipt=cases["learned"]["proposal"]
    base=Term.read(q["operation"]["relation"])
    target=Term.read(receipt["relation"])
    first,second=unpack(base.atom),unpack(target.atom)
    require(q["operation"]["id"]==base.identity and receipt["id"]==target.identity and
            key(receipt["program"])==r["program"] and r["bound"]["equivalent"] and
            all(second.solve(v)==y for v,y in q["statements"]),"Changed warehouse answer")
    evidence=[[3,-1,4],[4,-1,3],[2,-3,3,7,-4],[],[0]*12,[1,-3,5,8,-2,4,0,9]]
    data=dict(directory=label,n=r["n"],limit=r["max_length"],width=r["cells"],
              studied=q["learning"]["claims"][0]["calls"],code=receipt["program"].strip(),
              first=json.loads(base.atom),second=json.loads(target.atom),
              inputs=q["statements"],checks=[[v,first.solve(v),second.solve(v)]for v in evidence],
              retained={k:v["decision"]for k,v in cases.items()})
    return data


def benchmarks(run):
    def result(f):
        return read(HOME/"results"/(f+".json"))
    name=run if run and (HOME/"results"/run/"additional.json").is_file() else ("delivery" if (HOME/"results/delivery/additional.json").is_file() else "integrated")
    tasks=result(name+"/whole")["summary"]
    second=result(name+"/additional")["summary"]
    fix=result("fix/results")
    reaction=result("perception/personal-visual")
    vote=result("perception/direct-code")
    info=result("first/language")["data"]["acts"]["scores"]["combined"]
    continuity=result("continuity/results")["summary"]
    validation=result("translation/results")
    sequence=result("motion/recheck")["initial_different_cases"]
    recurrent=result("motion/actual/repeat/results")["methods"]
    patterns=result("combinations/result")["groups"]["mixture"]
    exercises=result("combinations/broader/practice/result")
    anonymous=result("combinations/broader/anonymous/result")
    submissions=result("natural/student/results")["all"]
    visual=result("craft/results")["result"]
    sessions=result(f"sessions/{name}/summary")if (HOME/f"results/sessions/{name}/summary.json").exists()else result("sessions/try-two/summary")
    return dict(version=name,programs=tasks,harder=second,interfaces=fix["interfaces"],
            student_n=submissions["initial_fault"],student=submissions["policies"]["full"],
            student_previous=submissions["policies"]["former_trace"]["changed_passed"],
            quality=visual["combined"]["design_quality_rating"],simple=visual["fixed"]["design_quality_rating"],
            controls=dict(passed=sessions["passed"],total=sessions["tests"],cases=sessions["stories"]),
            sequence=sequence,actual=recurrent["ordered"]["existing"],learned=recurrent["learned"]["existing"],
            patterns=patterns,exercises=exercises["outcome"]["pursue"],exercise_n=exercises["eligible"],
            exercise_base=result("practice/result")["outcome"]["pursue"]["passed"],
            anonymous=anonymous["analysis"],anonymous_base=result("unseen/result")["analysis"]["off"]["solved"],
            repair=fix["procedures"]["denoise"],views=reaction["regular"],n=reaction["count"],
            people=reaction["people"],votes=dict(count=vote["n"],result=vote["scores"]["estimate"]["correct"]),
            intent=info,improvement=continuity,detected=validation["wrong"]["found"],
            mutations=validation["wrong"]["hidden_mutations"],checked=validation["sweep"])


def information(root,release):
    manifest=read(root/"tour.json")
    require(manifest["verdict"]["passed"],"Open the raw partial record for a held exercise")
    base={}
    summaries=[]
    for record in manifest["journey"]:
        title=record["label"]
        folder=root/title
        t=read(folder/"summary.json")
        pins=record["scope"]
        require(t["episode"]==pins["episode"] and key(t["decision"])==pins["decision"]
                and all(sha(folder/file)==h for file,h in pins["artifacts"].items()),
                "Tour data changed")
        base[title]=t
        graph=read(folder/"world.json")
        count=Scene.verify(graph)
        summaries.append(dict(tag=title,checkpoint=t["checkpoint"],origin=graph["counts"],
                   profile=record["profile"],count=count,latent=len(graph["learned"]),
                   timing=record["ms"],episode=t["episode"]))
    joined=read(root/"joined/chain.json")
    source=joined["invoice"]
    wasm=(root/"joined/invoice.wasm").read_bytes()
    require(digest(wasm)==source["translation"]["wasm"],"Different binary")
    wasm_expression(Binary("invoice",(INT,)*3,INT,"",wasm))
    initial=base["start"]
    second=base["revise"]
    practice=initial["practice"]
    return dict(revision=manifest["source"]["revision"],audit=manifest["audit"],
         checks=manifest["verdict"]["checks"],duration=manifest["elapsed"],learner=second["model"],
         runs=summaries,work=second["totals"],request=initial["brief"],initial=programs(initial),
         revised=programs(second),questions=second["forecast"]["new_questions"][:3],
         effects=second["decision"]["chosen"]["effects"]["after"]["checks"],
         broken=second["decision"]["chosen"]["effects"]["before"]["failed"],
         invoice=source["observations"],proof=source["translation"],wasm=base64.b64encode(wasm).decode("ascii"),
         statements=base["challenge"]["observations"],rechecked=base["recheck"]["observations"],
         delivery={v:database(base[v])for v in ("budget","ordinary","unique")},restore=joined["restore"]["agrees"],
         cover=gallery(base,base.get("cover")),practice=practice["outcome"]["decision"],
         measures=benchmarks(release),subject=manifest["project"],stock=warehouse())


def render(root,destination=None,release=None):
    """Use a file URL and relative links. The page never needs a local or remote server."""
    root=Path(root).resolve(strict=True)
    file=Path(destination)if destination else root/"open.html"
    if not destination:
        require(not file.exists(),"Preserve earlier guide")
    def link(d):
        short=os.path.relpath(d,file.parent).replace(os.sep,"/")
        return quote(short,safe="/.-_")+"/"
    data=information(root,release)
    data.update(assets=link(root),home=link(HOME))
    template=TEMPLATE.read_text(encoding="utf-8")
    encoded=canonical(data).decode("ascii").replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    require(template.count("__BUNDLE__")==1,"Page binding missing")
    output=template.replace("__BUNDLE__",encoded)
    atomic(file,output.encode("utf-8"))
    return file
