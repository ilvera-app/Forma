"""Pinned public research data only. Do not execute benchmark code."""
from pathlib import Path
import hashlib,subprocess,sys
D=Path(__file__).resolve().parent
sources={
 'train':('SWE-bench','e48e2bd1e9fecd5bbd641e9414ac59da9f2e69f6','0ba403a7060af657e1f0476937a703726c07da15b759836694b16e553705a10f'),
 'test':('SWE-bench_Verified','c104f840cc67f8b6eec6f759ebc8b2693d585d4a','a45b1fe4e2f0c8390b2b2938ac83e92ed5979000856808f3679c07812e9e6dcd')}
def file(split):
    name,rev,sha=sources[split]
    target=D/(split+'.parquet')
    if not target.exists():
        for ref in [rev,'main']:
            url=f'https://huggingface.co/datasets/princeton-nlp/{name}/resolve/{ref}/data/{split}-00000-of-00001.parquet'
            p=subprocess.run(['curl.exe','-fsSL','--max-time','180','-o',str(target),url])
            if not p.returncode and hashlib.sha256(target.read_bytes()).hexdigest()==sha:break
    if hashlib.sha256(target.read_bytes()).hexdigest()!=sha:raise ValueError('dataset digest mismatch')
    return target
if __name__=='__main__':
    for split in sys.argv[1:]:print(file(split))
