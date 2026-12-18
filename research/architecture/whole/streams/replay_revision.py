"""Make the missing standard library import available to the frozen report function."""
from revision_run import D,put,sha
import revision_run
import itertools
if __name__=='__main__':
    assert __debug__
    put(D/'revision-report.json',dict(initial=sha(D/'revision-lock.json'),harness=sha(D/'revision2-lock.json'),
                               wrapper=sha(D/'replay_revision.py'),reason='supply itertools for displaying results'))
    revision_run.itertools=itertools
    revision_run.main()
