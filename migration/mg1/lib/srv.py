import subprocess, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
W1 = os.path.dirname(HERE)
MG = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/mg1')
class Srv:
    def __init__(self):
        e = dict(os.environ, NODE_PATH=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/tsmeasure/tools/node_modules'), TZ='UTC',
                 WORKDIRS=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/model/real4/r2/work,C:/Users/ilver/Desktop/AI/data_night/reader/model/real4/r2/work'))
        self.p = subprocess.Popen(['node', '--max-old-space-size=3000', MG + '/ts/m1srv.ts'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=open(MG + '/out/srv_%d.err' % os.getpid(), 'w'), env=e, text=True, encoding='utf8', bufsize=1)
        self.n = 0
    def call(self, cmd, **kw):
        self.n += 1
        self.p.stdin.write(json.dumps(dict(id=self.n, cmd=cmd, **kw)) + '\n'); self.p.stdin.flush()
        l = self.p.stdout.readline()
        if not l: raise RuntimeError('server died')
        return json.loads(l)
    def close(self):
        try: self.p.stdin.close(); self.p.terminate()
        except Exception: pass
