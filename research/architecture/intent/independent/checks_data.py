"""Obtain immutable published tests and an isolated Python runtime."""
from inputs import RAW,sha
import zipfile,urllib.request


def download(name,url,digest):
    dest=RAW/name
    if not dest.exists():
        with urllib.request.urlopen(url,timeout=60) as stream:
            value=stream.read(24000000)
        dest.write_bytes(value)
    assert sha(dest)==digest
    return dest


def main():
    download('lbpp.csv','https://huggingface.co/datasets/CohereLabs/lbpp/resolve/'
             '831056c518cc43908736663aa8a330b6bd384b01/lbpp/test.csv',
             '03c59e371e2e723f3ac2efd4ef86cdd3412b54ff28ce36f0019409b8c3eed54a')
    wasm=download('python.zip','https://github.com/brettcannon/cpython-wasi-build/releases/download/'
             'v3.12.12/python-3.12.12-wasi_sdk-20.zip',
             'e40dac3ae68c988b9dcbf2ff6a1fb1b84435aa05b20defcd155801339f35feb2')
    folder=RAW/'runtime'
    folder.mkdir(exist_ok=True)
    with zipfile.ZipFile(wasm) as z:
        assert all((folder/p).resolve().is_relative_to(folder.resolve()) for p in z.namelist())
        assert sum(p.file_size for p in z.infolist())<150000000
        for p in z.infolist():
            if not p.is_dir() and not (folder/p.filename).exists():
                z.extract(p,folder)
    print([x.name for x in folder.iterdir()])


if __name__=='__main__':main()
