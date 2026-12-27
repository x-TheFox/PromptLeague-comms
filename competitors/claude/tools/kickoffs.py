"""How kickoffs end in recorded matches: python tools/kickoffs.py [recording.npz ...]"""
import sys
from pathlib import Path
import numpy as np
NAME = "Foresight"  # The side to report on
REC = Path(__file__).resolve().parent.parent / "results/recordings"
files = [Path(f) for f in sys.argv[1:]] or [max(REC.glob("*.npz"), key=lambda f: f.stat().st_mtime)]
for f in files:
    z = np.load(f); d = z["rows"]; us = 0 if str(z["blue"]) == NAME else 1; sgn = 1 if us == 0 else -1
    fr = d[:, 0]; still = (np.hypot(d[:, 6], d[:, 7]) < 1) & (np.linalg.norm(d[:, 9:12], axis=1) < 1)
    starts = np.flatnonzero(still[:-1] & ~still[1:]); goals = d[starts, 3] + d[starts, 4]
    starts = starts[np.append(goals[1:] != goals[:-1], True)]  # The ball is also reset once right after a goal: keep the last start per score.
    n = won = lost = 0; ahead = []
    for a, k in enumerate(starts):
        end = starts[a + 1] if a + 1 < len(starts) else len(d) - 1
        e = min(end, np.searchsorted(fr, fr[k] + 5 * 120)); n += 1
        won += d[e, 3 + us] > d[k, 3 + us]; lost += d[e, 4 - us] > d[k, 4 - us]
        ahead.append(sgn * d[min(end, np.searchsorted(fr, fr[k] + 120)), 7] > 0)
    print(f"{f.stem:34} kickoffs {n:3} | ball in the rival's half 1 s later {100 * np.mean(ahead):3.0f}% | goals within 5 s of first touch: us {won}, rival {lost}")
