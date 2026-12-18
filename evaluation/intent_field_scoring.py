"""Flatten the 4x4 pixel grid before duplicate checking. Preserve the frozen seeds."""
from . import intent_field_trial as trial,intent_worlds as worlds
from forma.paths import seal,sha
import sys
if __name__=="__main__":
    s=trial.spec()
    x,y=worlds.digits()
    worlds.digits=lambda:(x.reshape(len(x),16),y)
    seal(trial.D/"grid.json",dict(version=sha(__file__),rows=len(x)))
    if sys.argv[1]=="run":trial.run(s)
    trial.grade(s)
