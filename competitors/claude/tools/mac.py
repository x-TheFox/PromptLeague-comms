"""Takes turns on the shared Mac: waits until it is free, reserves it, runs a command, then lets go.

python tools/mac.py <who> "<why>" <expected minutes> -- <command ...>
python tools/mac.py            Shows who holds it. Exit code 1 if that is somebody, or a game is running.

Free means: nobody alive holds .machine-reservation.json (in the folder with all workspaces) and no Rocket League is running.
"""
import json, os, subprocess, sys, time
from pathlib import Path
FILE = Path(os.environ.get("MAC_RESERVATION") or next(p for p in Path(__file__).resolve().parents if (p / "Prompt-League").is_dir()) / ".machine-reservation.json")


def holder():
    try: d = json.loads(FILE.read_text()); os.kill(int(d["pid"]), 0); return d
    except PermissionError: return d
    except (OSError, ValueError, KeyError): return None


def game():
    out = subprocess.run(["ps", "axo", "command"], capture_output=True, text=True).stdout.splitlines()
    return any("RocketLeague.exe" in l and not l.startswith(("/bin/", "zsh", "sh ")) and "mac.py" not in l for l in out)


def reserve(who, why, minutes):
    if holder() or game(): return False
    if FILE.exists() and not holder(): FILE.unlink(missing_ok=True)  # Left behind by a process that is gone.
    tmp = FILE.with_name(f".machine-reservation.{os.getpid()}")
    tmp.write_text(json.dumps(dict(who=who, pid=os.getpid(), why=why, since=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), expected_minutes=minutes)))
    try: os.link(tmp, FILE); return True  # Fails if someone was quicker.
    except FileExistsError: return False
    finally: tmp.unlink()


if __name__ == "__main__":
    if "--" not in sys.argv:
        h = holder(); print(h or "nobody holds it", "| game running" if game() else "| no game"); sys.exit(bool(h or game()))
    k = sys.argv.index("--"); who, why, minutes = sys.argv[1:4]
    while not reserve(who, why, int(minutes)): time.sleep(5)
    try: code = subprocess.call(sys.argv[k + 1:])
    finally:
        if (holder() or {}).get("pid") == os.getpid(): FILE.unlink(missing_ok=True)
    sys.exit(code)
