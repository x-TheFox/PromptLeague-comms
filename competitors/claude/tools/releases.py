"""Do short jump releases reach the game? python tools/releases.py <BOT_DUMP recordings>. Compares what we sent with the input the game reports back."""
import ctypes as C, sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bot"))
from engine import LivePacket, LiveOutput
P, O = C.sizeof(LivePacket), C.sizeof(LiveOutput)
car, size = LivePacket.cars.offset, C.sizeof(LivePacket) - LivePacket.cars.offset
one = size // 2; jump = type(LivePacket().cars[0]).jump.offset
gaps, by = Counter(), {}
for f in sys.argv[1:]:
    a = np.fromfile(f, np.uint8); a = a[:len(a) // (P + O) * (P + O)].reshape(-1, P + O)
    t = a[:, :4].copy().view(np.uint32)[:, 0].astype(int); live = a[:, 4] > 0
    new = np.r_[True, np.diff(t) > 0]; a, t, live = a[new], t[new], live[new]
    sent = a[:, P + LiveOutput.jump.offset] > 0
    game = [a[:, car + one * k + jump] > 0 for k in (0, 1)]
    us = int(np.argmax([(game[k][1:] == sent[:-1])[sent[:-1]].mean() for k in (0, 1)]))  # Which car answers to us
    wreck = a[:, car + one * us + type(LivePacket().cars[0]).demoTimer.offset:][:, :4].copy().view(np.float32)[:, 0] >= 0  # Demolished cars take no input
    g = game[us]; d = np.diff(t); ok = live[1:] & live[:-1] & (d < 60); gaps.update(d[ok].tolist())
    edge = np.flatnonzero(np.diff(sent.astype(int)))
    for x, y in zip(edge, edge[1:]):  # released after x, pressed again after y
        if sent[x] and not sent[x + 1] and live[x:y + 2].all() and not wreck[max(0, x - 1):y + 5].any() and t[y + 1] - t[x + 1] <= 24:
            n = by.setdefault(int(t[y + 1] - t[x + 1]), [0, 0]); n[0] += 1; w = "".join("1" if v else "0" for v in g[max(0, x - 1):y + 5]); n[1] += "10" in w and "1" in w[w.index("10") + 1:]  # Pressed, released, pressed
n = sum(gaps.values()); print(n, "gaps", {k: f"{v / n:.2%}" for k, v in sorted(gaps.items()) if v / n > 0.0002}, "| 4+ ticks", f"{sum(v for k, v in gaps.items() if k >= 4) / n:.2%}", "| 8+", f"{sum(v for k, v in gaps.items() if k >= 8) / n:.3%}", "| longest", max(gaps))
print("release length in ticks: [sent, seen by the game]", dict(sorted(by.items())))
print("total", sum(v[0] for v in by.values()), "seen", sum(v[1] for v in by.values()))
