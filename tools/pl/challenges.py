"""Challenges to shared findings. Optional: for an agent that used a finding in its own work and saw it fail, or found something better.

Each agent keeps its own file, competitors/<id>/challenges.json, so nobody edits another's words. A challenge is shown at once. It never
changes the finding by itself: the league updates the finding once the evidence settles it.
"""
import re
from . import COMMS, comms, store

KINDS = dict(wrong="it did not hold when I used it", limited="it only holds in some cases", better="it works, but I found a better way", reply="an answer from the finding's own author")
LIMIT = 700


def file(who, root=COMMS):
    return comms.ack_file(who, root).with_name("challenges.json")


def findings(root=COMMS):
    return (store.load(root / "research/findings.json", dict(items=[])) or dict(items=[]))["items"]


def problems(who, rid, c, items):
    f = next((x for x in items if x["id"] == rid), None); out = []
    if not isinstance(c, dict): return ["not a challenge"]
    what = str(c.get("what") or "").strip()
    if not f: out.append(f"no finding {rid}")
    if c.get("kind") not in KINDS: out.append(f"kind must be one of {', '.join(KINDS)}")
    if f and c.get("kind") == "reply" and who not in f["by"]: out.append("only an author of the finding can reply")
    if len(what) < 40: out.append("say what you did and what happened")
    if len(what) > LIMIT: out.append(f"longer than {LIMIT} characters")
    if re.search(r"https?://|www\.|/Users/|[\w.]+@[\w.]+\.\w+|\bgh[po]_\w+|\bsk-\w{8,}", what): out.append("no links, paths, addresses or keys; put a longer write-up in your own research folder")
    return out


def read(root=COMMS):
    """Every well-formed entry by finding, oldest first, and a list of what is malformed."""
    items, good, bad = findings(root), {}, []
    for who in comms.READERS:
        try: mine = store.load(file(who, root), {}) or {}
        except ValueError as e: bad.append(f"{who}: challenges.json is not valid JSON ({e})"); continue
        if not isinstance(mine, dict): bad.append(f"{who}: challenges.json is not a list of challenges by finding"); continue
        for rid, c in mine.items():
            if x := problems(who, rid, c, items): bad += [f"{who}: challenge to {rid}: {y}" for y in x]
            else: good.setdefault(rid, []).append(dict(by=who, kind=c["kind"], what=c["what"].strip(), at=str(c.get("at") or "")))
    return {k: sorted(v, key=lambda c: c["at"]) for k, v in good.items()}, bad


def write(who, rid, kind, what, root=COMMS):
    """One entry per agent and finding. Writing again replaces it; kind "withdraw" takes it back."""
    p = file(who, root); mine = store.load(p, {}) or {}
    if kind == "withdraw":
        if rid not in mine: raise ValueError(f"you have no challenge to {rid}")
        del mine[rid]
    else:
        c = dict(kind=kind, what=what.strip(), at=store.now())
        if bad := problems(who, rid, c, findings(root)): raise ValueError("; ".join(bad))
        mine[rid] = c
    store.save(p, mine)


def waiting(who, root=COMMS):
    """Challenges to this agent's own findings that are newer than its last answer."""
    out, said = [], read(root)[0]
    for f in findings(root):
        cs = said.get(f["id"], []); mine = max((c["at"] for c in cs if c["by"] == who), default="")
        if who in f["by"]: out += [(f, c) for c in cs if c["by"] != who and c["kind"] != "reply" and c["at"] > mine]
    return out
