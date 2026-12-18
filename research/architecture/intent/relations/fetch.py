"""Pin public data files, use safetensors only. Run once before offline evaluation."""
import subprocess,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).parent/'encoder'
P.mkdir(exist_ok=True)
revision='1110a243fdf4706b3f48f1d95db1a4f5529b4d41'
def fetch(name):
    for ref in [revision,'main']:
        code=subprocess.call(['curl.exe','--max-time','120','-fsSL','-o',str(P/name),
            f'https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/{ref}/{name}'])
        if not code:break
    assert code==0
    sha=hashlib.sha256((P/name).read_bytes()).hexdigest()
    if name=='model.safetensors':assert sha=='53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db'
    return name+' '+sha+' '+ref
with ThreadPoolExecutor(5) as pool:
    records=list(pool.map(fetch,['config.json','model.safetensors','tokenizer.json','vocab.txt','tokenizer_config.json']))
(P/'hashes.txt').write_text('\n'.join(records))
print(*records,sep='\n')
