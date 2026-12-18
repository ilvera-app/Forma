"""Repeat exposed projects with the transfer policy and extra measurement budget enabled.

All decisions remain separate from the first and second campaigns. Offering
extra computation only to the full method rules out an equal-cost claim.
"""
from __future__ import annotations

from dataclasses import replace
import sys
from . import project_repeat,project_rescore,history_predict,history_grade
from .project_predict import LIMITS

NEW=replace(LIMITS,learn_changes=True,discover=True)
HISTORY="experience"


def main(args):
    what,*params=args
    if what=="history":
        history_predict.predict(params[0],release=HISTORY,limits=NEW)
    elif what=="score":
        target=history_predict.DEST/HISTORY
        history_grade.lock(target)
        history_grade.score(target,history_predict.HERE/HISTORY)
    elif what=="repeat":
        name,source=params
        project_repeat.run(name,source,{"control":"revisited","work":"adapted"}[source],limits=NEW)
    elif what=="commit":
        print(project_rescore.commit("revisited","adapted","observed"))
    elif what=="measure":
        project_rescore.grade(params[0],"revisited","adapted","observed")
    else:
        raise ValueError(what)


if __name__=="__main__":
    main(sys.argv[1:])
