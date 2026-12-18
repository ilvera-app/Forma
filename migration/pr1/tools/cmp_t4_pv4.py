import sys, importlib.util
spec = importlib.util.spec_from_file_location('mind', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/mind.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
AI=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
for k in sys.argv[1:]:
    a = m.t3_to_t2_layout(open(AI+'t4/ty1/out/rust/'+k+'.rs',encoding='utf8').read()).replace('\r','').strip()
    try: b = open(AI+'pv4/rust/'+k+'.rs',encoding='utf8').read().replace('\r','').strip()
    except Exception: b=None
    norm=lambda s: '\n'.join(l for l in s.split('\n') if l.strip())
    print(k, 'no pv4 file' if b is None else ('SAME' if norm(a)==norm(b) else 'DIFF len %d vs %d'%(len(a),len(b))))
