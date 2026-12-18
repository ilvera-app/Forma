"""Record the attention broadcast correction made before the first training update."""
from evaluation import terminal_general as base
from discovery.endpoint_net import Endpoints
from forma.paths import *
import sys
def verify():
    protocol=base.design()
    seal(base.D/"correction.json",dict(version=sha(__file__),original=key(protocol),files=[
        sha(HOME/"discovery/endpoint_net.py"),sha(HOME/"evaluation/endpoint_train.py"),sha(base.D.parent/"meta/corrected.json")]))
    return protocol
if __name__=="__main__":
    s=verify()
    base.Endpoints=Endpoints
    if sys.argv[1]=="run":base.run(s,"transfer")
    base.grade(s)
