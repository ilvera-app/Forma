"""Quantify static website markup from the CC-BY release. Do not execute code or load any links."""
from inputs import RAW, read, SOURCES, sha
import concurrent.futures, hashlib, urllib.request, json, time, re
from collections import Counter
import math


def source_files(site,listing):
    root=site['path']
    assert root.startswith('outputs/') and '..' not in root
    group=[name for name in listing if name.startswith(root)]
    index=root+'index.html'
    assert index in group
    css=sorted([name for name in group if name.lower().endswith('.css')],key=lambda n:(-listing[n]['size'],n))
    return [index]+css[:2]


def get_source(pair):
    key,meta=pair
    dest=RAW/'markup'/hashlib.sha256(key.encode()).hexdigest()
    if not dest.exists():
        name,ref=SOURCES['sites']
        url=f'https://huggingface.co/datasets/{name}/resolve/{ref}/'+urllib.parse.quote(key)
        for i in range(4):
            try:
                with urllib.request.urlopen(url,timeout=35) as f:
                    data=f.read(meta['size']+1)
                assert len(data)==meta['size']
                if 'lfs' in meta:
                    assert hashlib.sha256(data).hexdigest()==meta['lfs']['sha256']
                else:
                    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()==meta['blobId']
                dest.write_bytes(data)
                break
            except urllib.error.HTTPError as e:
                if e.code not in (429,500,502,503,504) or i==3:raise
                time.sleep(max(int(e.headers.get('Retry-After','5')),5)*2**i)
            except (TimeoutError,urllib.error.URLError):
                if i==3:raise
                time.sleep(2**i)
    if dest.stat().st_size!=meta['size']:raise ValueError(key)
    return dest.read_text(encoding='utf8',errors='replace')


def measure(site,listing):
    parts=[get_source((name,listing[name])).lower() for name in source_files(site,listing)]
    raw=parts[0]
    html=re.sub(r'<script\b.*?</script>', ' ',raw,flags=re.S)
    css=' '.join(re.findall(r'<style\b[^>]*>(.*?)</style>',html,flags=re.S)+parts[1:])
    html=re.sub(r'<style\b.*?</style>', ' ',html,flags=re.S)
    inline=' '.join(re.findall(r'style="([^"]*)"',html))
    css+=' '+inline
    features={}
    for name,p in [('sections',r'<section\b'),('landmark',r'<(?:main|nav|header|footer)\b'),
                   ('headers',r'<h[123]\b'),('button',r'<button\b'),('img',r'<img\b'),
                   ('alternative',r'\balt='),('aria',r'\baria-'),('icons',r'<svg\b'),
                   ('links',r'<a\b'),('forms',r'<(?:form|input|label)\b')]:
        features[name]=math.log1p(len(re.findall(p,html)))
    for name,pattern in [('responsive',r'@media'),('reduced',r'prefers-reduced-motion'),
                         ('focus',r':focus'),('flexible',r'clamp\('),('grid',r'display:\s*grid'),
                         ('vars',r'var\(--'),('shadow',r'box-shadow'),('motion',r'@keyframes'),
                         ('blur',r'blur\('),('gradient',r'-gradient'),('typography',r'font-family'),
                         ('spacing',r'letter-spacing'),('leading',r'line-height'),
                         ('decorations',r'border-radius'),('hover',r':hover')]:
        features[name]=math.log1p(len(re.findall(pattern,css))*10000/(500+len(css)))
    features['palette']=math.log1p(len(set(re.findall(r'#[a-f0-9]{6}\b',css))))
    features['sizes']=math.log1p(len(set(re.findall(r'font-size:\s*([^;}]+)',css))))
    features['sizes_css']=math.log1p(len(css))
    features['text']=math.log1p(len(re.findall(r'\w+',re.sub(r'<[^>]+>',' ',html))))
    features['files']=math.log1p(site['n_files'])
    return features


def main():
    (RAW/'markup').mkdir(exist_ok=True)
    listing=json.loads((RAW/'files.json').read_text())
    outputs=read('outputs')
    print(len(outputs),'sites',sum(len(source_files(x,listing)) for x in outputs),'files',flush=True)
    result=[]
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        for i,(site,metrics) in enumerate(zip(outputs,pool.map(lambda x:measure(x,listing),outputs),strict=True)):
            result.append(dict(task=site['task_slug'],model=site['model_id'],features=metrics))
            if i%30==0:print('measured',i,flush=True)
    (RAW/'site-features.json').write_text(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
