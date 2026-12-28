# Purpose: people think, read, go for lunch. When they come back, are their notes still there? Three storeys: the card (small, instant), the normal memory (medium), an SSD (large, slower). Which share of the rounds finds its notes, and how long does the first token take?
import numpy as np
from collections import OrderedDict
READ, CPU, SSD = 71e-6, 3e-6, 27e-6          # seconds per token: read again, from normal memory (PCIe 5, two cards), from an SSD (12 GB/s)
def play(rooms, n=100000, hours=8, seed=0):          # rooms in tokens for card, CPU, SSD
    r = np.random.default_rng(seed); ev = []
    for c in range(n // 6):
        t, L = r.uniform(0, hours * 3600), r.lognormal(7.6, .5)
        for _ in range(int(r.geometric(1 / 6))): ev.append((t, c, L)); L += r.lognormal(5.8, .5); t += r.lognormal(4.6, 1.3)          # pause: middle 100 s, some an hour and more
    S = [OrderedDict() for _ in rooms]; used = [0.] * len(rooms); hit = np.zeros(len(rooms) + 1); T = []
    def put(k, c, L):
        if k == len(rooms): return
        S[k][c] = L; used[k] += L
        while used[k] > rooms[k]: o, l = S[k].popitem(last=False); used[k] -= l; put(k + 1, o, l)          # full: whoever hasn't come for longest moves down a storey
    for t, c, L in sorted(ev):
        k = next((k for k in range(len(rooms)) if c in S[k]), None); known = 0.
        if k is not None: known = S[k].pop(c); used[k] -= known
        hit[-1 if k is None else k] += 1; T.append(.05 + known * (0, CPU, SSD)[k or 0] + (L - known) * READ); put(0, c, L)
    return hit / hit.sum(), np.median(T), np.quantile(T, .95)
if __name__ == "__main__":
    M = 1000 / .328; print("100,000 rounds in 8 hours, conversations of about 3,000 tokens and more, pauses of 100 s in the middle\n" + f"{'where notes can lie':44} | card | CPU | SSD | read again | first token: middle, slowest 5%")
    for n, k in (("only the card, 40 GB", [40 * M]), ("+ 1,000 GB of normal memory", [40 * M, 1000 * M]), ("+ 8,000 GB of SSD", [40 * M, 1000 * M, 8000 * M])): h, a, b = play(k); h = list(h[:-1]) + [0] * (3 - len(k)) + [h[-1]]; print(f"{n:44} | " + " | ".join(f"{x:4.0%}" for x in h[:3]) + f" | {h[3]:10.0%} | {a * 1000:.0f} ms, {b * 1000:,.0f} ms")
