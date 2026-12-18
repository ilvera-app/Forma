"""Review stored runs and isolate a second-claim test in a disposable database."""
import sqlite3
import tempfile
from pathlib import Path
from store import Memory, digest
from checkpoint import Checkpoints


def copy_store(source, target):
    a = sqlite3.connect(source.resolve().as_uri() + '?mode=ro', uri=True)
    b = sqlite3.connect(target)
    try:
        a.backup(b)
    finally:
        a.close()
        b.close()


def review(root, work):
    stores = {}
    for label, path, cls in [('first', 'memory.sqlite', Memory),
                             ('scale', 'scale/sample.sqlite', Checkpoints),
                             ('tracking', 'consequences/memory.sqlite', Checkpoints),
                             ('recall', 'recall/episodes.sqlite', Memory)]:
        db = work / label
        copy_store(root / path, db)
        m = cls(db)
        stores[label] = m
        events = {h for h, in m.db.execute('select id from events')}
        seen = set()
        for branch, head in m.db.execute('select branch,id from heads'):
            for h, _, _, _ in m.events(head):
                refs = m.load(h, full=True)
                assert refs == m.load(h)
                for ref in refs.values():
                    m.bytes(ref)
                seen.add(h)
        assert seen == events
        blobs = list(m.db.execute('select id,data from blobs'))
        assert all(digest(data) == key for key, data in blobs)
        print(label, len(events), 'events', len(blobs), 'verified blobs')
    first, scale, tracking, recall = stores.values()
    assert first.head() == scale.head()
    assert first.head() in {h for h, *_ in tracking.events(tracking.head())}
    assert all(tracking.load(tracking.head())[k] == v for k,v in first.load(first.head()).items())
    overlap = set(tracking.load(tracking.head())) & set(recall.load(recall.head()))
    print('Original head preserved through migration and tracker. Shared top-level record keys with recall:', sorted(overlap))
    h = next(h for h, _, reason, _ in first.events(first.head()) if reason == 'audit 10')
    original = first.get(h, 'claim/save')
    evidence = {'evidence/'+r:first.get(h, 'evidence/'+r) for r in original['requires']}
    blobs = {first.bytes(k) for entry in evidence.values() for k in entry['artifacts']}
    failed = False
    for cls in (Memory, Checkpoints):
        test = cls(work / cls.__name__, create=True)
        a = test.commit(None, 'replay recorded support', {'claim/save':original, **evidence}, blobs=blobs)
        assert test.inspect(a, 'save')['eligible']
        other = first.get(h, 'claim/save')
        other['identity'][0] += 1
        b = test.commit(a, 'new requester without any receipt', {'claim/second':other})
        test.close()
        test = cls(work / cls.__name__)
        assert test.inspect(b, 'save')['eligible']
        result = test.inspect(b, 'second')
        failed |= result['eligible'] or result['permission'] is not None
        print(cls.__name__, 'second requester without evidence: eligible =', result['eligible'],
              'permission =',result['permission'], 'FAIL' if result['eligible'] else 'PASS')
        test.close()
    for m in stores.values():
        m.close()
    return failed


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        raise SystemExit(int(review(Path(__file__).resolve().parent, Path(tmp))))
