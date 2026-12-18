"""Source acquisition and metadata. No evaluation outcomes are printed."""
from pathlib import Path
import urllib.request, json, hashlib, sys, concurrent.futures
D=Path(__file__).resolve().parent
RAW=D/'raw'
sys.path.insert(0,str(D/'vendor'))
SOURCES={
    'sites':('contralabs/Frontier-Design-Benchmark','79a245ddfb2bdebfd83ba0d9db2103942de06fa0'),
    'code':('amazon/CodePrefBench','75b564c30ff61f9b01176e3c13d081b71ebdfc3e'),
    'arena':('lmarena-ai/arena-human-preference-55k','18c298340948c0e7f7727399fd459cca6ce0ca6f')}
FILES={'sites':['data/'+s+'.parquet' for s in ('votes','briefs','outputs','rubric_scores')],
       'code':['eval/human-preference-alignment.jsonl.gz'],'arena':['train.csv']}


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def pull(source):
    dataset,revision=SOURCES[source]
    uri=f'https://huggingface.co/api/datasets/{dataset}/revision/{revision}?blobs=true'
    with urllib.request.urlopen(uri,timeout=35) as f:
        meta=json.load(f)
    assert not meta['gated'] and meta['sha']==revision
    listing={item['rfilename']:item for item in meta['siblings']}
    if source=='sites':
        (RAW/'files.json').write_text(json.dumps(listing))
    got={}
    for name in FILES[source]:
        obj=listing[name]
        dest=RAW/Path(name).name
        if not dest.exists():
            uri=f'https://huggingface.co/datasets/{dataset}/resolve/{revision}/{name}'
            temp=dest.with_suffix(dest.suffix+'.part')
            with urllib.request.urlopen(uri,timeout=90) as f, temp.open('wb') as out:
                while data:=f.read(262144):
                    out.write(data)
            assert temp.stat().st_size==obj['size']
            temp.replace(dest)
        assert dest.stat().st_size==obj['size']
        raw=sha(dest)
        if 'lfs' in obj:assert raw==obj['lfs']['sha256']
        else:assert hashlib.sha1(f"blob {obj['size']}\0".encode()+dest.read_bytes()).hexdigest()==obj['blobId']
        got[dest.name]=raw
        print(source,name,dest.stat().st_size,flush=True)
    return got


def read(name):
    import duckdb
    table=duckdb.read_parquet(str(RAW/(name+'.parquet')))
    return [dict(zip(table.columns,row,strict=True)) for row in table.fetchall()]


if __name__=='__main__':
    RAW.mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        results=dict(zip(FILES,pool.map(pull,FILES),strict=True))
    (D/'sources.json').write_text(json.dumps(dict(repositories=SOURCES,files=results),indent=2))
