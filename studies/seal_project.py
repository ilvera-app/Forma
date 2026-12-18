"""Package the two clean controls, entirely separately from inference."""
from .workshop import ROOT,REPORT,REPOS
from .read_source import original
from .damage import pack,VIEW
from forma.paths import seal,sha,read


if __name__=="__main__":
    for name in REPOS:
        subject=original(name)
        directory=ROOT/"control"/name
        fingerprint=pack(subject,directory/"tasks.pack")
        seal(directory/"inputs.json",dict(name=name,commit=subject.revision,data=fingerprint,
           contract=read(VIEW/name/"inputs.json")["contract"]))
        print(name,fingerprint)
