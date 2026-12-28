# Purpose: how do graphics cards talk to each other? First: how long does it take to move a model or a KV cache over which cable? Then a round in a circle (all-reduce), in which every card gets the sum of all: once naively over one card, once as a ring. Counted: how much goes over the busiest cable?
import numpy as np
LINK = {"network 100 Gbit/s": 12.5, "InfiniBand 400 Gbit/s": 50, "PCIe 5, 16 lanes": 64, "NVLink 4 (H100)": 450, "NVLink 5 (B200)": 900, "NVLink 6 (Rubin)": 1800, "own memory (H100)": 3350}          # GB per second in one direction
def star(x):          # everybody sends to card 0, it adds up and sends back
    n = len(x); load = np.zeros(n); s = x[0].copy()
    for i in range(1, n): s += x[i]; load[0] += x[i].nbytes; load[i] += x[i].nbytes
    return [s.copy() for _ in range(n)], load.max(), 2
def ring(x):          # each card only talks to its neighbour; everything is cut into n pieces that go round
    n = len(x); P = [np.array_split(a.copy(), n) for a in x]; load = np.zeros(n); rounds = 0
    for step in range(n - 1):          # first lap: add up
        out = [(i, (i - step) % n, P[i][(i - step) % n].copy()) for i in range(n)]; rounds += 1
        for i, k, d in out: P[(i + 1) % n][k] += d; load[i] += d.nbytes
    for step in range(n - 1):          # second lap: hand on the finished sums
        out = [(i, (i + 1 - step) % n, P[i][(i + 1 - step) % n].copy()) for i in range(n)]; rounds += 1
        for i, k, d in out: P[(i + 1) % n][k] = d; load[i] += d.nbytes
    return [np.concatenate(p) for p in P], load.max(), rounds
if __name__ == "__main__":
    print(f"{'over':22} | GB/s | model of 70 GB | KV cache of a conversation (2 GB) | one layer’s values (1 MB)"); [print(f"{n:22} | {g:4g} | {70 / g:12.2f} s | {2 / g * 1000:28.0f} ms | {1e-3 / g * 1e6 + (5 if g < 100 else 1):.0f} µs") for n, g in LINK.items()]
    r = np.random.default_rng(0); print("\nall add up the same 8 MB table, every card needs the sum\ncards | busiest cable, over one card | as a ring | rounds in the ring")
    for n in (2, 4, 8, 64): x = [r.random(1_000_000) for _ in range(n)]; (a, la, _), (b, lb, k) = star(x), ring(x); assert np.allclose(a[0], sum(x)) and all(np.allclose(q, a[0]) for q in b); print(f"{n:5} | {la / 1e6:25.0f} MB | {lb / 1e6:6.0f} MB | {k}")
