"""PR3: who is correctly rounded? node Math.pow vs Rust powf on random inputs where they differ (mpmath 200-bit reference)."""
import subprocess, struct, random, mpmath, json
mpmath.mp.prec = 300
R = random.Random(5)
def h(x): return '%016x' % struct.unpack('<Q', struct.pack('<d', x))[0]
def f(hx): return struct.unpack('<d', struct.pack('<Q', int(hx, 16)))[0]
xs = [(R.uniform(0, 2), 2.4) for _ in range(20000)] + [(R.uniform(0, 10), R.uniform(-10, 10)) for _ in range(20000)]
inp = '\n'.join(h(x) + ' ' + h(y) for x, y in xs) + '\n'
rr = subprocess.run(['./rpow.exe'], input=inp, capture_output=True, text=True).stdout.split()
js = 'const L=require("fs").readFileSync(0,"utf8").trim().split("\n");const b=new DataView(new ArrayBuffer(8));const fh=(s)=>{b.setBigUint64(0,BigInt("0x"+s));return b.getFloat64(0)};const th=(x)=>{b.setFloat64(0,x);return b.getBigUint64(0).toString(16).padStart(16,"0")};console.log(L.map(l=>{const[p,q]=l.split(" ");return th(Math.pow(fh(p),fh(q)))}).join("\n"))'
nn = subprocess.run(['node', '-e', js], input=inp, capture_output=True, text=True).stdout.split()
diff = node_cr = rust_cr = 0
for (x, y), a, b in zip(xs, nn, rr):
    if a != b:
        diff += 1
        t = mpmath.power(mpmath.mpf(x), mpmath.mpf(y))
        ea = abs(mpmath.mpf(f(a)) - t); eb = abs(mpmath.mpf(f(b)) - t)
        if ea < eb: node_cr += 1
        elif eb < ea: rust_cr += 1
print(json.dumps({'inputs': len(xs), 'differ': diff, 'node_closer': node_cr, 'rust_closer': rust_cr}))
