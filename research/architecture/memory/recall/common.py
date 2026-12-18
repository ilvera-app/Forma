import itertools,json,random,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from store import Memory, Missing, digest, encode

orders=list(itertools.permutations(range(3)))
def generate(seed,lo,hi):
    rng=random.Random(seed)
    return [[[rng.randint(1,4) for _ in range(3)] for _ in range(rng.randint(lo,hi))] for _ in range(32)]

def remap(batches,order):
    return [[[row[i] for i in order] for row in batch] for batch in batches]

def write(name,obj):
    Path(name).write_bytes(encode(obj))
def read(name):
    return json.loads(Path(name).read_bytes())

def stream(batches,cases):
    return json.loads(subprocess.check_output(['node','stream.cjs'],input=encode(dict(batches=batches,cases=cases))))

def records(memory,head):
    return {k:memory.get(head,k) for k in memory.load(head) if k.startswith('episode/')}
