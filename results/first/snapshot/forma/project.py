"""Addressable source, broad attention, close inspection and immutable project edits."""
from __future__ import annotations

import ast
from collections import Counter, defaultdict
from dataclasses import dataclass
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import warnings

import numpy as np
from . import measure
from .mind import squash
from .paths import digest, key, require


SKIP = {".git", ".svn", ".hg", ".idea", ".vscode", ".venv", "venv", "__pycache__", "node_modules",
        ".tox", ".pytest_cache", "target", ".cache", ".ssh", ".aws", ".azure", ".gnupg", ".mypy_cache"}
PRIVATE = {".env", ".netrc", ".npmrc", ".pypirc", "credentials", "credentials.json", "secrets.json",
           "id_rsa", "id_ed25519", ".git-credentials"}
EXTENSIONS = set(".py .pyi .js .cjs .ts .mjs .go .rs .sh .html .tsx .jsx .css .scss .md .txt .toml "
                 ".java .c .cpp .h .hpp .cs .json .rst .sql .xml .ini .yml .yaml .vue .rb .php .swift "
                 ".dart .lua .kt .svelte .zig .ex .wat".split())
IMPORT = re.compile(r"(?:from\s+|require\s*\(\s*|import\s+|#include\s+|include\s+)[\"']([^\"'\s]+)")
CAP = 512 * 1024


def sensible(name):
    low = name.lower()
    return (low not in PRIVATE and not low.startswith(".env.") and
            not low.endswith((".key", ".pem", ".p12", ".pfx", ".kdbx")))


def relpath(path):
    require(isinstance(path, str) and path and "\\" not in path and ":" not in path and
            not path.startswith("/") and not any(p in {"", ".", ".."} for p in path.split("/")),
            "Unsafe or empty project reference")
    return path


def parse_python(text):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            return ast.parse(text)
    except (ValueError, SyntaxError, UnicodeError, RecursionError, OverflowError):
        return None


@dataclass(frozen=True)
class File:
    path: str
    receipt: str
    body: str | None
    symbols: tuple
    imports: tuple
    calls: tuple
    status: str

    @classmethod
    def create(cls, path, content):
        relpath(path)
        raw = content.encode() if isinstance(content,str) else content
        receipt = digest(raw)
        if b"\x00" in raw or len(raw)>CAP:
            return cls(path, receipt, None, (), (), (), "opaque")
        try:
            body = raw.decode("utf-8")
        except UnicodeDecodeError:
            return cls(path, receipt, None, (), (), (), "encoding")
        uses = set(IMPORT.findall(body))
        symbols, calls = [], set()
        status = "text"
        if path.lower().endswith((".py", ".pyi")):
            tree = parse_python(body)
            status = "syntax missing" if tree is None else "parsed"
            if tree:
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        symbols.append((node.name, node.lineno, node.end_lineno))
                    elif isinstance(node,ast.ImportFrom):
                        uses.add("."*node.level + (node.module or ""))
                        if not node.module:
                            uses.update("."*node.level + ref.name for ref in node.names)
                    elif isinstance(node,ast.Import):
                        uses.update(v.name for v in node.names)
                    elif isinstance(node,ast.Call):
                        name = getattr(node.func,"id",getattr(node.func,"attr",None))
                        if name:
                            calls.add(name)
        else:
            for n,line in enumerate(body.splitlines(),1):
                for match in measure.decl.finditer(line):
                    symbols.append((match[1], n, n))
            calls = set(re.findall(r"\b([A-Za-z_]\w+)\s*\(", body))
        return cls(path,receipt,body,tuple(sorted(symbols)),tuple(sorted(uses)),tuple(sorted(calls)),status)


def _dependency_names(item, token):
    parent = list(PurePosixPath(item.path).parent.parts)
    if item.path.endswith((".py",".pyi")) and "/" not in token:
        hops = len(token)-len(token.lstrip("."))
        base = parent[:max(0,len(parent)+1-hops)] if hops else []
        suffix = token[hops:].split(".") if token[hops:] else []
        if base or suffix:
            stem = "/".join(base+suffix)
            yield stem+".py"
            yield stem+"/__init__.py"
        return
    if not token or token.startswith("/") or ":" in token:
        return
    parts = parent if token.startswith(".") else []
    for bit in token.split("/"):
        if bit == "..":
            if not parts:
                return
            parts.pop()
        elif bit and bit!=".":
            parts.append(bit)
    stem = "/".join(parts)
    yield stem
    for ext in (".js",".ts",".tsx",".jsx"):
        yield stem+ext
        yield stem+"/index"+ext


def search_rows(matrix):
    return squash(matrix[:, :170])


def _measure(bags, query):
    n = len(bags)
    seen = Counter()
    lens = []
    for count in bags:
        seen.update(query.keys() & count.keys())
        lens.append(sum(count.values()))
    mean = max(1.,sum(lens)/n)
    weight = {k:math.log((n+1)/(seen[k]+.5))*math.log1p(q) for k,q in query.items()}
    out = np.zeros((n,6),np.float32)
    for i, bag in enumerate(bags):
        total = [0.]*5
        for word in sorted(query.keys() & bag.keys()):
            f, v = bag[word], weight[word]
            total[0] += v*2.5*f/(f+1.5*(.25+.75*lens[i]/mean))
            total[1] += v
            total[2] += v*v
            total[3] = max(v,total[3])
            total[4] += v*math.log1p(f)
        out[i] = [*total,math.log1p(lens[i])]
    return out


class Project:
    def __init__(self, identity, files, missing=None):
        require(bool(identity) and files,"No accessible project input")
        self.name = identity
        self.files = {k:files[k] for k in sorted(files)}
        self.omitted = dict(sorted((missing or {}).items()))
        self.manifest = {k:v.receipt for k,v in self.files.items()}
        self.revision = key([identity,self.manifest,self.omitted])
        providers = defaultdict(set)
        for path, f in self.files.items():
            for name,_,_ in f.symbols:
                providers[name].add(path)
        self.links = {}
        self.reverse = defaultdict(set)
        self.related = {}
        for path,f in self.files.items():
            addresses = set()
            for token in f.imports:
                addresses.update(x for x in _dependency_names(f,token) if x in self.files and x!=path)
            self.links[path] = sorted(addresses)
            for x in addresses:
                self.reverse[x].add(path)
            hints = set()
            for symbol in f.calls:
                if len(providers[symbol]) == 1:
                    hints.update(providers[symbol])
            self.related[path] = sorted(hints - {path} - addresses)
        self._bags = {}

    @classmethod
    def from_text(cls, name, contents):
        return cls(name,{p:File.create(p,raw) for p,raw in contents.items()})

    @classmethod
    def scan(cls, root, name=None, previous=None, byte_limit=128*1024**2, file_limit=50000):
        root = Path(root).resolve(strict=True)
        require(root.is_dir(), "Project root must be a directory")
        files, omitted = {}, {}
        total = 0
        def unreadable(err):
            raise OSError("Unobservable project directory") from err
        for start, folders, names in os.walk(root,onerror=unreadable,followlinks=False):
            parent = Path(start)
            for folder in sorted(folders):
                d = parent / folder
                if folder in SKIP or d.is_symlink() or os.path.isjunction(d) or not sensible(folder):
                    folders.remove(folder)
                    omitted[d.relative_to(root).as_posix()+"/"] = "excluded tree"
            folders.sort()
            for filename in sorted(names):
                path = parent/filename
                rel = path.relative_to(root).as_posix()
                require(len(files)+len(omitted)<file_limit, "Project file budget reached")
                if not sensible(filename) or path.is_symlink() or path.suffix.lower() not in EXTENSIONS:
                    omitted[rel] = "outside source scope"
                    continue
                try:
                    stat0 = path.stat(follow_symlinks=False)
                    if not stat.S_ISREG(stat0.st_mode) or stat0.st_size>CAP:
                        omitted[rel] = "type or size"
                        continue
                    require(path.resolve().is_relative_to(root), "Link outside project")
                    with path.open("rb") as f:
                        raw = f.read(CAP+1)
                    stat1 = path.stat(follow_symlinks=False)
                    require((stat0.st_ino,stat0.st_mtime_ns,stat0.st_size)==
                            (stat1.st_ino,stat1.st_mtime_ns,len(raw)), "Source changed during observation")
                except OSError:
                    omitted[rel] = "unavailable"
                    continue
                total += len(raw)
                require(total <= byte_limit, "Project byte budget reached")
                if previous and previous.manifest.get(rel)==digest(raw):
                    files[rel]=previous.files[rel]
                else:
                    files[rel]=File.create(rel,raw)
        return cls(name or root.name,files,omitted)

    def summary(self):
        return dict(project=self.name,revision=self.revision,files=len(self.files),
                    symbols=sum(len(v.symbols) for v in self.files.values()),
                    links=sum(map(len,self.links.values())), possible_links=sum(map(len,self.related.values())),
                    status=dict(Counter(v.status for v in self.files.values())),omitted=len(self.omitted),
                    coverage="selected source files and statically identifiable references")

    def index(self):
        return dict(**self.summary(),manifest=self.manifest,excluded=self.omitted,dependencies=self.links,
                    suggestions=self.related,definitions={p:v.symbols for p,v in self.files.items() if v.symbols})

    def source(self, path):
        item = self.files.get(relpath(path))
        require(item and item.body is not None, "Missing source text")
        require(item.receipt==digest(item.body.encode()), "Changed source")
        return item.body

    def close(self, paths, *, hints=False):
        seen, pending = set(paths), list(paths)
        while pending:
            p = pending.pop()
            more = self.reverse.get(p,set())-seen
            if hints:
                more = more | (set(self.related.get(p,()))-seen)
            pending.extend(sorted(more))
            seen.update(more)
        return sorted(seen)

    def change(self, previous):
        old = previous or {}
        old_map = old.get("manifest",{})
        changed = {p for p in set(old_map)|set(self.manifest) if old_map.get(p)!=self.manifest.get(p)}
        combined = defaultdict(set)
        for relations in (self.links,old.get("dependencies",{})):
            for p,deps in relations.items():
                for dep in deps:
                    combined[dep].add(p)
        affected, pending = changed.copy(), list(changed)
        while pending:
            more = combined[pending.pop()]-affected
            pending.extend(more)
            affected.update(more)
        return dict(changed=sorted(changed),affected=sorted(affected),prior=old.get("revision"),
                    exclusions_changed=old.get("excluded",{})!=self.omitted)

    def imagine(self, base, patches):
        require(base==self.revision,"Stale project revision")
        merged = dict(self.files)
        targets = set()
        for path,expected,body in patches:
            require(relpath(path) not in targets,"Overlapping changes")
            require(self.manifest.get(path)==expected,"Original bytes changed")
            require(path not in self.omitted and (expected is not None or path not in self.files),
                    "Unavailable or existing target")
            require(not any(path.startswith(k) for k in self.omitted if k.endswith("/")),
                    "Excluded target")
            targets.add(path)
            merged[path]=File.create(path,body)
        return Project(self.name,merged,self.omitted)

    def possibilities(self, request):
        clean = measure.sanitize(request[:32768])
        query = measure.terms(clean)
        low = clean.lower().replace("\\","/")
        paths = list(self.files)
        text = [self.files[p].body or "" for p in paths]
        if not self._bags:
            self._bags.update(names=[measure.terms(p) for p in paths],
                              stems=[measure.terms(p.rsplit("/",1)[-1].split(".")[0]) for p in paths],
                              body=[measure.terms(s) for s in text],
                              defs=[measure.terms(" ".join(measure.decl.findall(s))) for s in text])
        meta = [[p.lower() in low,p.rsplit("/",1)[-1].lower() in low,p.count("/"),
                 bool(re.search(r"(^|[/_.-])(tests?|specs?)([/_.-]|$)",p.lower())),
                 p.endswith((".md",".rst",".txt"))] for p in paths]
        a,b,c,d = [_measure(self._bags[k],query) for k in ("names","stems","body","defs")]
        coarse = np.column_stack((a,b,meta,c,d)).astype("f")
        ids = measure.shortlist(coarse)
        selected = [paths[i] for i in ids]
        extra = measure.analyze(clean,selected,[text[i] for i in ids])
        x = search_rows(np.hstack((measure.normalize(coarse)[ids],extra)))
        return selected,x,coarse[ids,17].copy()

    def focus(self, request, mind, budget=5, method="shared"):
        paths,x,prior = self.possibilities(request)
        est = mind.read("locate", x)
        order = np.argsort(-prior,kind="stable") if method=="literal" else est.order()
        top = []
        for j in order[:budget]:
            path=paths[j]
            f=self.files[path]
            top.append(dict(path=path,source=f.receipt,probability=float(est.p[j]),
                            query_score=float(prior[j]),spans=f.symbols[:10],
                            depends_on=self.links[path],affected=self.close([path])))
        return top,est.latent[order[0]]
