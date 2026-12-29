# Purpose: nobody can watch a run for three weeks. A guard reads the numbers of every step and reports: loss jumps up, turns into “not a number”, gradients explode, speed falls. Four runs with trouble built in; when does it ring, and what's the bill for a run nobody watched?
import math, numpy as np
from collections import deque
class Guard:
    def __init__(s, n=50): s.loss, s.speed, s.grad, s.n = deque(maxlen=n), deque(maxlen=n), deque(maxlen=500), n
    def look(s, step, loss, grad, tok):
        out = None
        if not math.isfinite(loss) or not math.isfinite(grad): out = "not a number: stop, back to the last good state"
        elif len(s.loss) == s.n:
            m, d = np.median(s.loss), np.median(np.abs(np.array(s.loss) - np.median(s.loss))) * 1.48 + 1e-6
            if loss > m + 12 * d and loss > 1.15 * m: out = f"loss {loss:.2f} instead of {m:.2f}: skip this group, look at the data"
            elif grad > 5 * np.median(list(s.grad)[:200]): out = f"gradient {grad:.0f} times as large as usual: lower the learning rate, go back"
            elif tok < .7 * np.median(s.speed): out = f"only {tok / np.median(s.speed):.0%} of the speed: a card or the data"
        if out is None: s.loss.append(loss); s.speed.append(tok); s.grad.append(grad)
        return out
def run(kind, n=3000, seed=0):
    r = np.random.default_rng(seed)
    for i in range(n):
        l, g, t = 2 + 6 * math.exp(-i / 400) + r.normal(0, .04), abs(r.normal(1, .1)), 100 + r.normal(0, 2)
        if kind == "bad data" and i == 1700: l *= 2.2
        if kind == "falls apart" and i >= 1200: g = 1.02 ** (i - 1200); l = l + .02 * 1.03 ** (i - 1200); l = l if l < 1e4 else float("nan")
        if kind == "lame card" and i >= 2100: t *= .55
        yield i, l, g, t
if __name__ == "__main__":
    for k in ("healthy", "bad data", "falls apart", "lame card"): G = Guard(); hits = [(i, m) for i, *x in run(k) if (m := G.look(i, *x))]; print(f"{k:12} → " + (f"step {hits[0][0]}: {hits[0][1]}" + (f" (and {len(hits) - 1} more times)" if len(hits) > 1 else "") if hits else "quiet for 3,000 steps"))
    nan = next(i for i, l, *_ in run("falls apart") if not math.isfinite(l)); up = next(i for i, l, *_ in run("falls apart") if i > 1200 and l > 3); print(f"   (in the third run the loss itself only stands out at step {up}, “not a number” comes at step {nan})")
    h = 64 * 359; print(f"\n64 cards cost ₹{h:,} an hour. A run that falls apart on Friday at 19:00 and is noticed on Monday at 9:00: 62 hours = ₹{62 * h:,}; with the guard: 10 minutes = ₹{h // 6:,}")
    print("written down for every run: version of the code, data (hash), settings, dice, machine list, loss, gradient, speed, exam results; without them you can't repeat it")
