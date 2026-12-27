"""Messages between the owner, the orchestrator and the competitors, as files in the shared repository.

A message is Markdown with a small header. States are kept apart on purpose:
published (the file exists) -> received -> understood -> applied. Only the recipient can claim the last three.
"""
import re, subprocess
from pathlib import Path
from . import COMMS, store

AGENTS = ("gemini", "claude", "gpt")
READERS = (*AGENTS, "orchestrator")             # "all" means the three entrants and the orchestrator
STATES = ("received", "understood", "applied", "declined")
KINDS = ("guidance", "announcement", "request", "question", "report", "delivery", "research", "submission", "incident")
NEED = ("id", "from", "to", "kind", "date", "priority", "subject")


def parse(text):
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise ValueError("no header")
    head = {}
    for line in m[1].splitlines():
        k, sep, v = line.partition(":")
        if not sep:
            raise ValueError(f"bad header line: {line!r}")
        head[k.strip()] = v.strip()
    head["to"] = [x.strip() for x in head.get("to", "").split(",") if x.strip()]
    return head, m[2]


def problems(head, seen=()):
    out = [f"missing {k}" for k in NEED if not head.get(k)]
    if head.get("kind") and head["kind"] not in KINDS:
        out.append(f"unknown kind {head['kind']}")
    out += [f"unknown recipient {t}" for t in head["to"] if t not in (*AGENTS, "all", "owner", "orchestrator")]
    if head.get("id") in seen:
        out.append(f"duplicate id {head['id']}")
    if head.get("supersedes") and head["supersedes"] not in seen:
        out.append(f"supersedes unknown message {head['supersedes']}")
    return out


def messages(root=COMMS):
    """Every message in id order, with its problems. A bad file is reported, never skipped silently."""
    out, seen = [], set()
    for p in sorted((root / "messages").glob("*.md")):
        try:
            head, body = parse(p.read_text(encoding="utf-8"))
            bad = problems(head, seen)
        except ValueError as e:
            head, body, bad = dict(id=p.stem, to=[]), "", [str(e)]
        seen.add(head.get("id"))
        out.append(dict(head, body=body, file=p.name, problems=bad))
    gone = {m["supersedes"]: m["id"] for m in out if m.get("supersedes")}
    for m in out:
        m["superseded_by"] = gone.get(m.get("id"))
    return out


def ack_file(who, root=COMMS):
    return root / ("orchestrator" if who == "orchestrator" else f"competitors/{who}") / "acks.json"


def acks(root=COMMS):
    return {a: store.load(ack_file(a, root), {}) or {} for a in READERS}


def ack_problems(root=COMMS):
    known, out = {m.get("id") for m in messages(root)}, []
    for a in READERS:
        try:
            mine = store.load(ack_file(a, root), {}) or {}
        except ValueError as e:
            out.append(f"{a}: acks.json is not valid JSON ({e})"); continue
        for k, v in mine.items():
            if k not in known:
                out.append(f"{a}: acknowledges unknown message {k}")
            if not isinstance(v, dict) or v.get("state") not in STATES:
                out.append(f"{a}: {k} has no valid state")
    return out


def board(root=COMMS):
    """For each message, what each recipient has actually said about it. Silence is shown as 'published'."""
    ack = acks(root)
    rows = []
    for m in messages(root):
        to = [a for a in READERS if (a in m["to"] or "all" in m["to"]) and a != m.get("from")]
        rows.append(dict(id=m.get("id"), sender=m.get("from"), date=m.get("date"), file=m["file"], subject=m.get("subject"), kind=m.get("kind"), superseded_by=m["superseded_by"], problems=m["problems"],
                         state={a: (ack[a].get(m.get("id")) or {}).get("state", "published") for a in to}))
    return rows


def unread(agent, root=COMMS):
    return [r for r in board(root) if r["state"].get(agent) == "published" and not r["superseded_by"]]


def acknowledge(agent, mid, state, note="", root=COMMS):
    if state not in STATES:
        raise ValueError(f"state must be one of {', '.join(STATES)}")
    if mid not in {m.get("id") for m in messages(root)}:
        raise ValueError(f"no message {mid}")
    p = ack_file(agent, root)
    a = store.load(p, {}) or {}
    a[mid] = dict(state=state, at=store.now(), note=note)
    store.save(p, a)


def post(sender, to, kind, subject, body, priority="normal", supersedes=None, root=COMMS):
    """Posting identical text to the same people twice returns the first message instead of a duplicate."""
    ms = messages(root)
    for m in ms:
        if m.get("from") == sender and m["to"] == list(to) and m.get("subject") == subject and m["body"].strip() == body.strip():
            return m["id"]
    mid = f"MSG-{1 + max([int(m['id'][4:]) for m in ms if re.fullmatch(r'MSG-[0-9]+', m.get('id') or '')], default=0):04d}"
    head = {"id": mid, "from": sender, "to": ", ".join(to), "kind": kind, "date": store.now(), "priority": priority, "subject": subject}
    if supersedes:
        head["supersedes"] = supersedes
    bad = problems(dict(head, to=list(to)), {m.get("id") for m in ms})
    if bad:
        raise ValueError("; ".join(bad))
    (root / "messages").mkdir(parents=True, exist_ok=True)
    (root / "messages" / f"{mid}.md").write_text("---\n" + "".join(f"{k}: {v}\n" for k, v in head.items()) + "---\n" + body.strip() + "\n", encoding="utf-8", newline="\n")
    return mid


def push(message, root=COMMS, tries=5):
    """Commit and push. Other agents post at the same moment, so our new messages move to the next free number if theirs got there first.

    Returns the renames, {old id: new id}. Text that mentions an old number has to be fixed by hand.
    """
    def git(*a, ok=True):
        r = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True)
        if ok and r.returncode:
            raise RuntimeError(f"git {a[0]}: {r.stderr.strip()}")
        return r.stdout
    renamed = {}
    for _ in range(tries):
        git("fetch", "-q", "origin", "main")
        theirs = set(git("ls-tree", "--name-only", "origin/main", "messages/").split())
        git("reset", "-q", "--soft", git("merge-base", "HEAD", "origin/main").strip())      # our unsent commits become one
        git("add", "-A")
        mine = [f for f in git("diff", "--cached", "--name-only", "--diff-filter=A", "HEAD", "--", "messages/").split()]
        for f in mine:
            if f in theirs:
                old, n = Path(f).stem, 1 + max(int(Path(x).stem[4:]) for x in theirs | set(mine) | {f"messages/{v}.md" for v in renamed.values()})
                new = f"MSG-{n:04d}"
                (root / "messages" / f"{new}.md").write_text((root / f).read_text(encoding="utf-8").replace(f"id: {old}\n", f"id: {new}\n", 1), encoding="utf-8", newline="\n")
                (root / f).unlink()
                renamed[old] = new
        git("add", "-A")
        if git("diff", "--cached", "--name-only"):
            git("commit", "-q", "-m", message)
        git("pull", "-q", "--rebase", "origin", "main")
        r = subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=root, capture_output=True, text=True)
        if r.returncode == 0:
            return renamed
    raise RuntimeError("could not push: " + r.stderr.strip())
