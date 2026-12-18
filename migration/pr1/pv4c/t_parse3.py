import sys, glob
import rust3
for p in sorted(glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/ty1/out/rust/*.rs'))):
    t = open(p, encoding='utf-8-sig').read()
    try:
        fns, consts, first = rust3.parse3(t)
        print('OK ', p.split('/')[-1], first, fns[first]['ptypes'], fns[first]['ret'])
    except Exception as e:
        print('ERR', p.split('/')[-1], str(e)[:100])
