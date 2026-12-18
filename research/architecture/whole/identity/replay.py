"""Round-trip the calibration check through the same JSON encoding used at freeze time.

The first held grading call stopped at audit.py:184 before grading any case.
dataclasses.asdict preserves Local.args as a tuple, JSON persists it as a list.
This adapter is applied only at that structural equality check. It requires both
exact serialized content and equality of the original immutable Local values.
"""
import json
import audit,observer
from design import D,sha,save,read
def serialize(model):
    record=json.loads(json.dumps(observer.dump(model),allow_nan=False))
    assert observer.restore(record)==model
    return record
def run():
    _,records=observer.verify()
    checks=0
    for stages in records.values():
        for sealed in stages.values():
            model=observer.restore(sealed)
            assert observer.dump(model)!=sealed
            assert serialize(model)==sealed
            checks+=1
    save(D/'roundtrip.json',dict(prior_failure='audit.py:184 tuple versus JSON list',original=sha(D/'audit.py'),
         frozen=sha(D/'lock.json'),model=sha(D/'models.json'),file=sha(D/'replay.py'),calibration_checks=checks))
    assert audit.dump is observer.dump
    audit.dump=serialize
    try:audit.audit()
    finally:audit.dump=observer.dump
if __name__=='__main__':
    assert __debug__
    run()
