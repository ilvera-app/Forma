"""Bind the learning artifacts, native interface and exact cases to this trial."""
import hashlib, json, sys, re
from pathlib import Path
D=Path(__file__).resolve().parent
I=D.parent


def mark(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lock(root,plans):
    paths=[D/p for p in ('effects.pt','forecasts.pt','training.json','effects-training.json',
                         'development.json','signed-development.json','controls.json','protocol.md',
                         'freeze.md','fit.py','lessons.py','train_effects.py','forecast.py','effects.py',
                         'reader.py','binding.py','native.py','signed.py','lock.py','bench_native.py')]
    for group in ('closure','assurance','repair','goals'):
        for pattern in ('*.py','*.pt'):
            paths.extend((I/group).glob(pattern))
    paths.extend((I/'relations/encoder').glob('*.*'))
    paths.extend(root/p for p in plans)
    return {str(p.relative_to(I).as_posix()):mark(p) for p in sorted(paths)}


def checked(root):
    data=json.loads((root/'pinned.json').read_text())
    actual=lock(root,data['files'])
    if actual!=data['hashes']:
        raise ValueError([name for name,v in actual.items() if data['hashes'].get(name)!=v])
    return mark(root/'pinned.json')


def prepare(root,files):
    if not __debug__:raise RuntimeError('assertions required')
    assert all((root/p).is_file() for p in files)
    data=dict(files=files,hashes=lock(root,files))
    with (root/'pinned.json').open('x') as out:
        out.write(json.dumps(data,indent=2))
    print(checked(root))

if __name__=='__main__':
    prepare(D,['changesets.txt','dispatch.txt'])
