"""Keep a typed overlay on the original project snapshot and append-only memory.

No source directory is an output. A branch is always a proposed state. Real
observations about such a branch are scoped to that branch's content.
"""
from __future__ import annotations

from collections import Counter
import contextlib
from functools import lru_cache
import json
from pathlib import Path
import sqlite3
import sys

from .paths import ARCH, WHOLE, STUDY, HOME, MODELS, require, key, read, sha, canonical, digest

sys.path[:0] = [str(ARCH / "memory"), str(ARCH / "foundation"), str(WHOLE)]
from checkpoint import Checkpoints
from store import Conflict, Missing
from core import Node, World
from claims import Report, Need, answer


PREFIX = "engineer/"
CURRENT = PREFIX + "current"
EVENT = PREFIX + "event"


@lru_cache(maxsize=1)
def version():
    """Pin the local implementation seen by this process, including auxiliary readers."""
    inventory={p.relative_to(HOME).as_posix():sha(p)
               for folder,patterns in ((HOME/"forma",("*.py","*.cjs","*.html")),(MODELS,("*.npz","*.json")))
               for pattern in patterns for p in sorted(folder.glob(pattern))}
    return dict(local=key(inventory),inventory=inventory)

STAGES = {
    "start": {"observe"},
    "observe": {"interpret"},
    "interpret": {"focus"},
    "focus": {"imagine"},
    "imagine": {"check"},
    "check": {"imagine", "decide"},
    "decide": {"render", "remember"},
    "render": {"remember"},
    "remember": {"reflect"},
    "reflect": {"dream", "practice", "finish"},
    "dream": {"dream", "practice", "finish"},
    "practice": {"judge"},
    "judge": {"finish"},
    "finish": set(),
}
ORIGINS = {
    "start": "session", "observe": "observed", "interpret": "proposed", "focus": "proposed",
    "imagine": "imagined", "check": "measured", "decide": "recommendation", "render": "measured",
    "remember": "memory", "reflect": "inferred", "dream": "imagined", "practice": "candidate",
    "judge": "evaluation", "finish": "session", "restore": "rollback",
}


def clone(source, target):
    require(not target.exists(), "Use a fresh destination for a history")
    with contextlib.closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as a:
        with contextlib.closing(sqlite3.connect(target)) as b:
            a.backup(b)


def inherited():
    """The measured end of the earlier connected replay. Never mutate the original."""
    old = STUDY / "raw/review4.sqlite"
    record = read(STUDY / "replay-audit.json")
    require(record["head"] == record["repeat"] and record["release"] is False, "Prior audit changed")
    return old, record["head"]


def preserve_power(tree):
    if isinstance(tree, dict):
        for k, v in tree.items():
            if k in {"permission", "authority", "live_token", "authorization"}:
                require(v is None, "A stored claim cannot grant permission", Conflict)
            preserve_power(v)
    elif isinstance(tree, (list, tuple)):
        for v in tree:
            preserve_power(v)


def condition(scope, obligations, judgments):
    """The gate accepts named check results only from the caller's independent measurement set.

    Each item is (name, boolean or unknown, producer, raw evidence). Group by exact
    scope. A contrary report remains a dispute even if more votes support one side.
    """
    register, events = {}, []
    for name, value, producer, evidence in judgments:
        if value is None:
            continue
        require(isinstance(producer, str) and producer.strip() and evidence, "Missing witness")
        event = Report(scope, name, value, key(evidence))
        register[event.key] = producer
        events.append(event)
    needs = [Need(name, sign) for name, sign in obligations]
    require(len(needs) == len(set(needs)), "Repeated condition")
    decision = answer(scope, needs, events, register)
    # Chapter 1's active graph is the independent Boolean eligibility check.
    rows = decision["requirements"]
    nodes = [Node("source", (), "observed") for _ in rows]
    values = {i: {"unknown": None, "conflict": False, "yes": True, "no": False}[r["state"]]
              for i, r in enumerate(rows)}
    nodes.extend([Node("all", tuple(range(len(rows)))), Node("gate", (len(rows),))])
    result = World(nodes, values).values[-1]
    require(result == (decision["satisfaction"] == "yes"), "Inconsistent verification")
    return dict(decision, satisfied=result, permission=None, witnesses=sorted(register))


class History:
    def __init__(self, path, inherit=False):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if inherit and not self.path.exists():
            source, _ = inherited()
            clone(source, self.path)
        self.db = Checkpoints(self.path, create=not self.path.exists())
        self.tip = self.db.head()
        self.start = self.tip
        if inherit:
            _, expected = inherited()
            cursor = self.tip
            while cursor and cursor != expected:
                cursor = self.db.parents[cursor]
            require(cursor == expected, "The original memory is absent", Missing)
        self.current = self.get(CURRENT)
        self.events = []

    @classmethod
    def workspace(cls,path,separate=False):
        """Apply inheritance on first use and respect the original lineage on every later open."""
        file=Path(path)
        if not file.exists():return cls(file,inherit=not separate)
        session=cls(file)
        try:
            cursor=session.tip
            if not cursor:return session
            while session.db.parents[cursor]:cursor=session.db.parents[cursor]
            # An independent workspace begins with its own recorded episode.
            opening=session.get(EVENT,at=cursor)
            if opening and opening["phase"]=="start"and opening["before"]is None:
                return session
            require(not separate,"This history inherited shared research. Use a fresh name for an independent history.",Conflict)
            _,expected=inherited()
            cursor=session.tip
            while cursor and cursor!=expected:cursor=session.db.parents[cursor]
            require(cursor==expected,"The original memory is absent",Missing)
            return session
        except BaseException:
            session.close()
            raise

    def __enter__(self):
        return self

    def close(self):
        self.db.close()

    def __exit__(self, *_):
        self.close()

    def get(self, name, default=None, at=None):
        h = self.tip if at is None else at
        if not h:
            return default
        # Checkpoints authenticates each transaction and indexes writes on open.
        # A question about one address need not rebuild every project's file map.
        require(h in self.db.parents, "Unknown checkpoint", Missing)
        try:
            reference = self.db._cell(h, name)
        except Missing:
            return default
        # A missing or corrupt referenced blob is an error, never a cache miss.
        obj=json.loads(self.db.bytes(reference))
        return default if obj is None else obj

    def read_blob(self, ref):
        return self.db.bytes(ref)

    def recall(self, project, name, default=None, at=None):
        return self.get(PREFIX + key(project) + "/" + name, default, at=at)

    def present(self, checkpoint):
        """A past result may remain auditable after its working view was rolled back."""
        cursor = self.tip
        while cursor:
            if cursor == checkpoint:
                return True
            entry = self.get(EVENT, at=cursor)
            if not entry:
                break
            if entry["phase"] == "restore":
                cursor = entry["payload"]["version"]
            else:
                cursor = self.db.parents[cursor]
        return False

    def confirm(self, outcome):
        """Bind a later use to the recorded selection and actual content on the active lineage."""
        from .life import episode
        info = outcome.brief
        mark = info["checkpoint"]
        require(self.present(mark), "Checkpoint is no longer active")
        status, events = episode(self, mark)
        end = events["finish"][0]
        outputs = end.get("artifacts", {"world.json": end.get("world")})
        require(status["episode"] == info["episode"] and
                key(events["decide"][0]) == key(info["decision"]) and
                key(outputs) == key({n:digest(r) for n,r in outcome.files.items()}) and
                all(self.read_blob(h) == outcome.files[k] for k,h in outputs.items()),
                "The saved decision and its artifacts do not agree")
        return dict(episode=status["episode"], checkpoint=mark, revision=status["revision"],
                    project=status["project"], decision=key(events["decide"][0]), artifacts=outputs)

    def begin(self, project, revision, request, model, contract, budget):
        require(bool(project and revision and request and model), "Incomplete scope")
        if self.current and self.current["phase"] != "finish":
            raise Conflict("Unfinished attempt. Recover the previous complete state first.")
        build=version()
        identity = dict(project=project, revision=revision, request=key(request), model=model,
                        contract=key(contract), seq=self.db.depth[self.tip]+1,
                        revision_of_engine=build["local"],ancestry=self.tip,settings=key(budget))
        scope = dict(**identity, episode=key(identity), phase="start", before=self.tip,
                     hard=contract, permission=None)
        self._commit(self.tip, scope, dict(request=request, budget=budget), {}, (canonical(build["inventory"]),))
        return scope["episode"]

    def step(self, expected, phase, detail, *, memory=None, blobs=()):
        require(self.current and phase in STAGES[self.current["phase"]], "Invalid transition", Conflict)
        require(not memory or phase in {"remember", "reflect", "judge", "finish"},
                "A proposal may not write durable memory", Conflict)
        state = dict(self.current, phase=phase)
        self._commit(expected, state, detail, memory or {}, tuple(blobs))

    def _commit(self, expected, scope, detail, memory, blobs):
        require(expected == self.tip, "Outdated hypothesis", Conflict)
        phase = scope["phase"]
        require(key(scope["hard"]) == scope["contract"], "Changed commitments", Conflict)
        prefix = PREFIX + key(scope["project"]) + "/"
        writes = {}
        for address, value in memory.items():
            require(address in {"map", "episodes", "preferences", "signals", "procedure", "edits","dynamics",
                                "prospective", "outlook", "reflection", "measurements"}, "Unknown memory family")
            writes[prefix + address] = value
        event = dict(before=expected, origin=ORIGINS[phase], phase=phase, episode=scope["episode"],
                     source=scope["revision"], payload=detail, assets=[digest(v) for v in blobs],
                     permission=None)
        writes.update({CURRENT: scope, EVENT: event})
        preserve_power(writes)
        new_head = self.db.commit(expected, "forma " + phase, writes, blobs=blobs)
        self.tip = new_head
        self.current = self.get(CURRENT)
        self.events.append(dict(head=self.tip, **event))

    def rollback(self, version):
        """Restore the named memory view, keeping the rejected branch as an ancestor."""
        require(self.tip and version in self.db.parents, "Unknown checkpoint", Missing)
        cursor = self.tip
        while cursor and cursor != version:
            cursor = self.db.parents[cursor]
        require(cursor == version, "Not an ancestor", Conflict)
        current = self.get(CURRENT, at=version)
        require(current is None or current["phase"] == "finish", "Choose a complete checkpoint")
        earlier = self.db.load(version)
        updates = {k: self.db.get(version, k) if k in earlier else None
                   for k in self.db.load(self.tip) if k.startswith(PREFIX)}
        updates[EVENT] = dict(before=self.tip, phase="restore", origin="rollback",
                              payload=dict(version=version), assets=[], permission=None)
        self.tip = self.db.commit(self.tip, "restore earlier memory", updates)
        self.current = current
        return self.tip

    def recover(self):
        if not self.current or self.current["phase"] == "finish":
            return self.tip
        mark = self.current["before"]
        if mark is not None:
            return self.rollback(mark)
        changes = {k: None for k in self.db.load(self.tip) if k.startswith(PREFIX)}
        changes[EVENT] = dict(before=self.tip, phase="restore", origin="rollback",
                              payload=dict(version=None), assets=[], permission=None)
        self.tip = self.db.commit(self.tip, "recover interrupted first run", changes)
        self.current = None
        return self.tip

    def audit(self):
        previous = None
        counts = Counter()
        previous_state = None
        refs = set()
        for h, branch, reason, writes in self.db.events(self.tip):
            require(branch == "main", "Unexpected branch", Missing)
            if EVENT in writes:
                event = self.db.get(h, EVENT)
                require(event["before"] == previous and ORIGINS[event["phase"]] == event["origin"],
                        "Broken receipt", Missing)
                state = self.db.get(h, CURRENT)
                phase = event["phase"]
                if phase != "restore":
                    require(phase == state["phase"] and state["episode"] == event["episode"]
                            and key(state["hard"]) == state["contract"], "Wrong source", Missing)
                    if phase == "start":
                        require(previous_state is None or previous_state["phase"] == "finish",
                                "Incomplete prior episode", Missing)
                        if "revision_of_engine"in state:
                            identity={k:v for k,v in state.items()
                                      if k not in {"episode","phase","before","hard","permission"}}
                            require(key(identity)==state["episode"]and previous==state["ancestry"]==state["before"]
                                and event["assets"]==[state["revision_of_engine"]]
                                and key(event["payload"]["request"])==state["request"]
                                and key(event["payload"]["budget"])==state["settings"],
                                "Inconsistent episode identity",Missing)
                    else:
                        require(previous_state and phase in STAGES[previous_state["phase"]]
                                and {**previous_state, "phase":phase} == state, "Changed episode", Missing)
                else:
                    ref = event["payload"]["version"]
                    require((self.db.get(ref, CURRENT) if ref and CURRENT in self.db.load(ref) else None)
                            == state, "Wrong recovery point", Missing)
                previous_state = state
                counts[phase] += 1
                refs.update(event["assets"])
                if phase=="finish"and "revision_of_engine" in state:
                    payload=event["payload"]
                    artifacts=payload.get("artifacts",{})
                    refs.update(artifacts.values())
                    graph=artifacts.get("world.json",payload.get("world"))
                    if graph:
                        from .world import Scene
                        obj=json.loads(self.read_blob(graph))
                        require(obj["scope"]==dict(episode=state["episode"],project=state["project"],
                                    revision=state["revision"]),"World is from a different episode",Missing)
                        Scene.verify(obj)
                preserve_power(event)
                preserve_power(state)
                refs.update(writes.values())
            previous = h
        for ref in refs:
            self.db.bytes(ref)
        require(previous == self.tip and self.db.load(self.tip, full=True) == self.db.load(self.tip),
                "Replay discrepancy", Missing)
        return dict(head=self.tip, counts=dict(counts), assets=len(refs), depth=self.db.depth[self.tip],
                    permission=None)
