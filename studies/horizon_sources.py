"""Download inert published source distributions for local test extraction. No setup code runs."""
from forma.paths import *
import urllib.request,tarfile,zipfile,sys,io,concurrent.futures
ROOT=STATE/"horizon"
OUT=HOME/"results/horizon"
GROUPS={
 "adaptive":"""caseconverter stringcase python-slugify python-string-utils titlecase humanize inflection text-unidecode Unidecode jellyfish textdistance pyhumps validators pathvalidate strsimpy python-utils natsort iteration-utilities coolname python-dateutil arrow pendulum ftfy inflect num2words cleanco wordninja python-roman markdownify html2text rapidfuzz pytimeparse pypinyin jaconv textwrap3 wcwidth""".split(),
 "projects":"""attrs click packaging bleach webencodings markdown mistune markupsafe Werkzeug Flask itsdangerous sphinx docutils pytest pluggy pytest-cov pyparsing black isort tomli tomlkit tomli-w iniconfig Babel python-dotenv ConfigArgParse dpath python-box dictdiffer deepdiff jsonpointer jmespath jsonpath-ng sortedcontainers cachetools bidict multidict python-benedict marshmallow cattrs dateparser parsedatetime pytz tzlocal yarl furl url-normalize hyperlink idna charset-normalizer chardet dateparser datauri slugid reactivex statistics hypothesis sortedcollections lark PyYAML regex sqlparse chameleon attrs-strict pytokens h11 h2 httpcore httptools starlette fastapi django-filter django-extensions beautifulsoup4 soupsieve orjson tabulate pydantic-settings fastjsonschema typer python-frontmatter pycountry platformdirs filelock urllib3 bottle toml python-json-logger loguru rich-click pydantic-extra-types zipp importlib-metadata Babel faker python-semantic-release semantic-version python-semver python-multipart six pyrsistent html5lib openpyxl python-docx python-pptx requests requests-toolbelt morecantile python-markdown-math pytest-mock pyfiglet graphql-core pint python-decouple Flask-Babel pydantic-core pympler jsonschema jsonschema-specifications pytest-regressions humanfriendly""".split(),
}
def get(url,n=25000000):
    req=urllib.request.Request(url,headers={"User-Agent":"Forma local evaluation/1.0"})
    with urllib.request.urlopen(req,timeout=30)as res:
        require(res.geturl().startswith("https://"),"Transport")
        raw=res.read(n+1)
        require(len(raw)<=n,"Size limit")
        return raw

def fetch(item):
    group,name=item
    path=ROOT/group/"sources"/(name+".archive")
    try:
        if path.exists() and path.with_suffix(".json").exists():
            pin=read(path.with_suffix(".json"))
            require(pin["hash"]==sha(path),"Changed source")
            return name,pin
        data=json.loads(get("https://pypi.org/pypi/"+name+"/json",8000000))
        file=next(r for r in data["urls"] if r["packagetype"]=="sdist" and not r["yanked"])
        require(file["url"].startswith("https://files.pythonhosted.org/") and file["size"]<=25000000,"Source not in range")
        blob=get(file["url"])
        require(digest(blob)==file["digests"]["sha256"],"Digest mismatch")
        pin=dict(url=file["url"],version=data["info"]["version"],hash=digest(blob),bytes=len(blob))
        atomic(path,blob);seal(path.with_suffix(".json"),pin)
        return name,pin
    except Exception as e:return name,dict(error=type(e).__name__+" "+str(e)[:100])


def files(group,name):
    path=ROOT/group/"sources"/(name+".archive")
    require(sha(path)==read(path.with_suffix(".json"))["hash"],"Changed project")
    size=0
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for f in z.infolist():
                if f.filename.endswith(".py") and f.file_size<=800000:
                    size+=f.file_size
                    if size>80000000:return
                    yield f.filename,z.read(f)
    else:
        with tarfile.open(path,"r:*") as z:
            for f in z:
                if f.isfile() and f.name.endswith(".py") and f.size<=800000:
                    size+=f.size
                    if size>80000000:return
                    yield f.name,z.extractfile(f).read()


if __name__=="__main__":
    group=sys.argv[1]
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        info=dict(pool.map(fetch,[(group,n)for n in sorted(set(GROUPS[group]))]))
    result={k:v for k,v in info.items()if "error"not in v}
    print(len(result),sum(r["bytes"]for r in result.values()),[(k,v["error"])for k,v in info.items()if "error"in v][:10])
    seal(ROOT/group/"sources.json",info)
