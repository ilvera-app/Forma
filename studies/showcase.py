"""Freeze a reproducible tour, then bind the offline reader to the named delivery."""
from __future__ import annotations
import sys
from forma.history import History
from forma.paths import HOME,STATE,seal,sha,read,component_name,require
from forma import tour,guide


def show(label,mode):
    root=HOME/"results/showcase"/component_name(label)
    state=STATE/"showcase"/(label+".sqlite")
    state.parent.mkdir(exist_ok=True,parents=True)
    if mode=="run":
        require(not state.exists()and not root.exists(),"Existing exercise")
        with History.workspace(state)as h:
            _,data=tour.run(h,save_to=root,notify=lambda n,r:print(n,flush=True))
            require(data["verdict"]["passed"],"Review failed")
            print(tour.verify(root,h),flush=True)
        return
    require(mode=="render"and state.exists()and root.exists(),"Missing run")
    with History.workspace(state)as h:
        records=tour.verify(root,h)
    require(records["head"]==records["current"],"Changed evidence")
    require((HOME/f"results/{label}/additional.json").exists(),"Release not graded")
    page=guide.render(root,release=label)
    main=guide.render(root,HOME/"START.html",label)
    print(seal(root/"presentation.json",dict(audit=records,local=sha(page),index=sha(main),
                   tour=sha(root/"tour.json"),release=label)),flush=True)


if __name__=="__main__":show(*sys.argv[1:])
