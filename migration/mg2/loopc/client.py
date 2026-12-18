"""e111 shim: same as m16c client but runs e111/ts/srv.ts, logs timing on close."""
import subprocess, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
NODE_ENV = dict(os.environ, NODE_PATH=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/tsmeasure/tools/node_modules'))
SRV = os.environ.get('E111_SRV', 'srv.ts')
class Srv:
    def __init__(self, env=None):
        e = dict(NODE_ENV); e.update(env or {})
        self.p = subprocess.Popen(['node', os.path.join(HERE, 'ts', SRV)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=open(os.path.join(HERE, 'out', 'srv_%d.err' % os.getpid()), 'w'), env=e, text=True, encoding='utf8', bufsize=1)
        self.n = 0; self.calls = 0
    def call(self, cmd, **kw):
        self.n += 1; self.calls += 1
        self.p.stdin.write(json.dumps(dict(id=self.n, cmd=cmd, **kw)) + '\n'); self.p.stdin.flush()
        line = self.p.stdout.readline()
        if not line: raise RuntimeError('server died')
        return json.loads(line)
    def close(self):
        try:
            t = self.call('timing'); open(os.path.join(HERE, 'out', os.environ.get('E111_TAG', 'x') + '_timing.jsonl'), 'a').write(json.dumps(t) + '\n')
        except Exception: pass
        try: self.p.stdin.close(); self.p.terminate()
        except Exception: pass
