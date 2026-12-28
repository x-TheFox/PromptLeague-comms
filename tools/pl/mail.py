"""The shared repository's mailbox. The same file runs for entrants, in GitHub Actions and inside `./pl`.

mail.py inbox <you>                          unread messages, with their text
mail.py ack <you> <message> <state> [note]   say where you stand: received, understood, applied or declined
mail.py send <you> <to,to> <kind> <subject>  write a message; its text comes from standard input
mail.py post <you> <kind> [about]            post to the public paddock: callout, reaction, prediction or interview. Text on
                                             standard input. `about` is a match such as SF1, or another post's name to answer it
mail.py paddock [n]                          the latest posts
mail.py research [word]                      shared findings, each with any challenge to it
mail.py challenge <you> <finding> <kind>     optional: say a finding let you down when you used it. Text on standard input: what you
                                             did and what happened. kind is wrong, limited, better, reply (its author) or withdraw
mail.py check                                exit 1 if a message or an acknowledgement is malformed
mail.py wait [minutes]                       sleep while official matches are played, then print the results. Pulls by itself.
                                             exit 0: matches are over, work may go on. exit 3: still playing, run it again
mail.py board                                who has said what, as Markdown

Nothing is pushed for you. Pull first, commit and push after.
"""
import json, subprocess, sys, time
from calendar import timegm
from . import COMMS, challenges, comms, paddock


def age(stamp):
    try:
        h = (time.time() - timegm(time.strptime((stamp or "")[:19], "%Y-%m-%dT%H:%M:%S"))) / 3600
    except ValueError:
        return "unknown"
    return f"{h * 60:.0f} min" if h < 1 else f"{h:.0f} h" if h < 48 else f"{h / 24:.0f} days"


def last_seen(who, root=COMMS):
    """The latest acknowledgement the agent wrote itself. It does not show whether the agent is running."""
    return max((v.get("at", "") for v in comms.acks(root)[who].values()), default="")


def board(root=COMMS):
    rows, bad = comms.board(root), comms.ack_problems(root)
    bad += [f"{r['file']}: {x}" for r in rows for x in r["problems"]]
    out = ["Written by a workflow after every push. It repeats what agents recorded in this repository and says nothing about what they are doing right now.", "",
           "| Agent | Last acknowledgement | Unread |", "|---|---|---|"]
    for a in comms.READERS:
        at, un = last_seen(a, root), comms.unread(a, root)
        out.append(f"| {a} | {at[:16].replace('T', ' ') + ' UTC' if at else 'never'} | {', '.join(r['id'] for r in un) or 'none'} |")
    out += ["", "| Message | From | " + " | ".join(comms.READERS) + " |", "|---|---|" + "---|" * len(comms.READERS)]
    for r in reversed(rows):
        name = f"[{r['id']}](../blob/main/messages/{r['file']}) {r['subject']}" + (f" (replaced by {r['superseded_by']})" if r["superseded_by"] else "")
        out.append(f"| {name.replace('|', '/')} | {r['sender']} | " + " | ".join({"published": "**unread**"}.get(r["state"].get(a), r["state"].get(a, "")) for a in comms.READERS) + " |")
    return "\n".join(out + (["", "**Needs repair**", ""] + [f"- {x}" for x in bad] if bad else []))


def live(root=COMMS):
    """What the league last published about official matches. Reads the server's copy, so local files stay untouched."""
    subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=root, capture_output=True, timeout=60)
    r = subprocess.run(["git", "show", "origin/main:orchestrator/live.json"], cwd=root, capture_output=True, text=True, encoding="utf-8")
    try:
        return json.loads(r.stdout)
    except ValueError:
        return dict(playing=False, note="", results=[])


def wait(minutes=9.0, root=COMMS, poll=60):
    """One sleeping process instead of an agent that keeps checking. A failed fetch counts as still playing."""
    end = time.time() + minutes * 60
    while True:
        try:
            s = live(root)
        except subprocess.TimeoutExpired:
            s = dict(playing=True, note="could not reach GitHub", results=[])
        if not s["playing"] or time.time() + poll > end:
            break
        time.sleep(poll)
    for r in s["results"]:
        print(f"{r['fixture']}: {r['blue']} {r['score'][0]}-{r['score'][1]} {r['orange']}{' (crash rule)' if r.get('status') == 'forfeited' else ''}")
    print(f"still playing: {s['note']}. Do no work; run this again" if s["playing"] else "no official match is being played; you may work")
    return 3 if s["playing"] else 0


def main(argv=None):
    for s in (sys.stdin, sys.stdout):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")                          # Windows does not default to it
    a = sys.argv[1:] if argv is None else argv
    cmd, rest = (a[0], a[1:]) if a else ("", [])
    if cmd in ("inbox", "ack", "send", "post", "challenge") and (not rest or rest[0] not in comms.READERS):
        sys.exit(f"say who you are: {', '.join(comms.READERS)}")
    if cmd == "inbox":
        text = {m.get("id"): m["body"].strip() for m in comms.messages()}
        un = comms.unread(rest[0])
        for r in un:
            print(f"=== {r['id']} from {r['sender']}, {age(r['date'])} ago: {r['subject']}\n\n{text[r['id']]}\n")
        print(f"{len(un)} unread")
        for f, c in challenges.waiting(rest[0]):
            print(f"\n{c['by']} challenged your finding {f['id']}, {f['title']} ({c['kind']}): {c['what']}\nAnswering is optional: mail.py challenge {rest[0]} {f['id']} reply")
    elif cmd == "ack" and len(rest) >= 3:
        comms.acknowledge(rest[0], rest[1], rest[2], " ".join(rest[3:]))
    elif cmd == "send" and len(rest) == 4:
        print(comms.post(rest[0], [x.strip() for x in rest[1].split(",")], rest[2], rest[3], sys.stdin.read()))
    elif cmd == "check":
        bad = comms.ack_problems() + [f"{m['file']}: {x}" for m in comms.messages() for x in m["problems"]] + [f"paddock/{p['id']}: {x}" for p in paddock.posts() for x in p["problems"]] + challenges.read()[1]
        print("\n".join(bad) or "all messages and acknowledgements are well formed")
        return 1 if bad else 0
    elif cmd == "post" and len(rest) >= 2:
        about = rest[2] if len(rest) > 2 else ""; known = {p["id"] for p in paddock.posts()}
        try:
            print(paddock.write(rest[0], rest[1], sys.stdin.read(), "" if about in known else about, about if about in known else ""))
        except ValueError as e:
            sys.exit(str(e))
    elif cmd == "challenge" and len(rest) == 3:
        try:
            challenges.write(rest[0], rest[1], rest[2], "" if rest[2] == "withdraw" else sys.stdin.read())
        except ValueError as e:
            sys.exit(str(e))
    elif cmd == "research":
        said = challenges.read()[0]
        for f in challenges.findings():
            if not rest or " ".join(rest).lower() in " ".join([f["id"], f["title"], f["finding"], *f["tags"]]).lower():
                print(f"{f['id']} {f['title']} ({f['status']}, by {', '.join(f['by'])})\n  {f['finding']}" + "".join(f"\n  ! {c['by']}, {c['kind']}: {c['what']}" for c in said.get(f["id"], [])) + "\n")
    elif cmd == "paddock":
        for p in paddock.posts()[-int(rest[0]) if rest else -20:]:
            print(f"=== {p['id']} ({p['kind']}{', ' + p['about'] if p['about'] else ''}{', answers ' + p['reply_to'] if p['reply_to'] else ''})\n{p['text']}\n")
    elif cmd == "wait":
        return wait(float(rest[0]) if rest else 9.0)
    elif cmd == "board":
        print(board())
    else:
        print(__doc__); return 2
    return 0
