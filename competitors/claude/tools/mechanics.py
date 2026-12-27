"""Counts mechanics for both cars from match recordings: python tools/mechanics.py [recording.npz ...] (default: newest).

Definitions (heights in uu; crossbar 642, ceiling 2044):
  aerial touch   a touch in the air with the car above 300; high aerial above 800
  air dribble    three or more own touches in one time off the ground, car above 300
  flip reset     in the air, a car that had used its jump or flip gets it back while its wheels face the ball at touching range
  reset flip     a flip that spends that reset before landing
  carry          ball held on the car for a second or more; flick: a flip out of a carry
  wall play      a touch while driving above 300; ceiling: a touch within 3 s of leaving the ceiling
  double tap     own touch, backboard bounce, own touch again within 3 s
  wavedash       a flip that lands within 0.25 s of starting; save: a touch on a ball that was going in
"""
import sys, pathlib
import numpy as np

COL = {n: i for i, n in enumerate(["x", "y", "z", "vx", "vy", "vz", "pitch", "yaw", "roll", "boost", "air", "jumped", "djumped", "dodged", "flipleft", "demo", "touch"])}
KEYS = ["touches", "aerial touches", "high aerials", "air dribbles", "flip resets", "reset flips", "carries", "flicks", "wall touches",
        "ceiling touches", "double taps", "wavedashes", "saves", "demos made", "goals", "aerial goals", "own goals", "avg speed", "avg boost", "air time %"]


def up(p, y, r):
    cp, sp, cy, sy, cr, sr = np.cos(p), np.sin(p), np.cos(y), np.sin(y), np.cos(r), np.sin(r)
    return np.stack([-cr * cy * sp - sr * sy, -cr * sy * sp + sr * cy, cp * cr], -1)


def goal_bound(b, v, side):
    """Whether a ball at b moving at v would cross goal line `side` (+1 or -1) within 2.5 s, floor bounces included."""
    if v[1] * side < 200: return False
    t = (side * 5120 - b[1]) / v[1]
    if t < 0 or t > 2.5 or abs(b[0] + v[0] * t) > 850: return False
    z, vz, s = b[2], v[2], 0.0
    while s < t:
        vz -= 650 / 60; z += vz / 60; s += 1 / 60
        if z < 93: z, vz = 93, abs(vz) * 0.6
    return z < 600


def analyse(rows):
    live = np.isin(rows[:, 2], [2, 3])  # Kickoff and active play
    t, ball, bv = rows[:, 5], rows[:, 6:9], rows[:, 9:12]
    score = rows[:, 3:5]
    out = []
    cars = [rows[:, 12 + 17 * i:29 + 17 * i] for i in range(2)]
    touches = [[k for k in range(1, len(rows)) if c[k, 16] != c[k - 1, 16] and c[k, 16] >= 0 and live[k]] for c in cars]
    for i, c in enumerate(cars):
        s = dict.fromkeys(KEYS, 0.0)
        side = 1 if i == 0 else -1  # Blue attacks +y.
        air = c[:, COL["air"]] != 0
        z = c[:, 2]
        u = up(c[:, 6], c[:, 7], c[:, 8])
        rel = ball - c[:, :3]
        dist = np.linalg.norm(rel, axis=1)
        under = -np.einsum("ij,ij->i", rel, u)  # How far the ball is on the wheels' side
        mine = touches[i]
        s["touches"] = len(mine)
        s["aerial touches"] = sum(air[k] and z[k] > 300 for k in mine)
        s["high aerials"] = sum(air[k] and z[k] > 800 for k in mine)
        s["wall touches"] = sum(not air[k] and z[k] > 300 for k in mine)
        n, reset, last_ceiling, start = 0, False, -9.0, 0
        for k in range(1, len(rows)):
            if not live[k]: n, reset = 0, False; continue
            if z[k] > 1950: last_ceiling = t[k]
            if not air[k]: n, reset = 0, False
            used = c[k - 1, 11] or c[k - 1, 13]
            if air[k] and air[k - 1] and used and not c[k, 11] and not c[k, 13] and z[k] > 200 and dist[k] < 220 and under[k] > 60:
                s["flip resets"] += 1; reset = True
            if c[k, 13] and not c[k - 1, 13]:
                if reset: s["reset flips"] += 1; reset = False
                j = k
                while j < len(rows) - 1 and t[j] - t[k] < 0.25 and air[j]: j += 1
                if not air[j] and z[k] < 120: s["wavedashes"] += 1
            if k in touching(mine):
                if air[k] and z[k] > 300:
                    n += 1
                    if n == 3: s["air dribbles"] += 1
                if t[k] - last_ceiling < 3 and air[k]: s["ceiling touches"] += 1
        flat = np.linalg.norm(rel[:, :2], axis=1)
        held = live & (flat < 170) & (rel[:, 2] > 90) & (rel[:, 2] < 190) & (z < 60)
        k = 0
        while k < len(rows):
            if not held[k]: k += 1; continue
            j = k
            while j < len(rows) - 1 and (held[j] or t[j] - t[k] < 0.1): j += 1
            if t[j] - t[k] >= 1.0:
                s["carries"] += 1
                w = (t >= t[j] - 0.15) & (t < t[j] + 0.35)
                if (c[w, 13] > 0).any(): s["flicks"] += 1
            k = j + 1
        for a, b in zip(mine, mine[1:]):
            if t[b] - t[a] < 3 and not any(a < q < b for q in touches[1 - i]):
                seg = slice(a, b)
                if ((ball[seg, 1] * side > 4950) & (ball[seg, 2] > 650)).any() and bv[b - 1, 1] * side < 0 and ball[b, 1] * side > 3000: s["double taps"] += 1
        for k in mine:
            # Judge a little before the touch: the ball was on its way into our goal, and afterwards it wasn't.
            a, b = max(0, k - 3), min(len(rows) - 1, k + 4)
            if goal_bound(ball[a], bv[a], -side) and not goal_bound(ball[b], bv[b], -side): s["saves"] += 1
        foe = cars[1 - i]
        s["demos made"] = sum(live[k] and foe[k, 15] >= 0 and foe[k - 1, 15] < 0 for k in range(1, len(rows)))
        for k in range(1, len(rows)):
            if score[k, i] > score[k - 1, i]:
                s["goals"] += 1
                prev = [(q, w) for w in (0, 1) for q in touches[w] if q <= k]
                if prev:
                    q, w = max(prev)
                    if w == i and air[q] and z[q] > 300: s["aerial goals"] += 1
                    if w != i: s["own goals"] += 1  # The rival touched it last.
        act = rows[:, 2] == 3
        s["avg speed"] = np.linalg.norm(c[act, 3:6], axis=1).mean()
        s["avg boost"], s["air time %"] = c[act, 9].mean(), 100 * air[act].mean()
        out.append(s)
    return out


_sets = {}
def touching(m):
    return _sets.setdefault(id(m), set(m))


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent / "results" / "recordings"
    files = sys.argv[1:] or sorted(root.glob("*.npz"))[-1:]
    for f in files:
        d = np.load(f)
        _sets.clear()
        a, b = analyse(d["rows"])
        print(f"\n{pathlib.Path(f).stem}\n{'':18}{str(d['blue'])[:14]:>15}{str(d['orange'])[:14]:>15}")
        for k in KEYS: print(f"{k:18}{a[k]:>15.0f}{b[k]:>15.0f}")
