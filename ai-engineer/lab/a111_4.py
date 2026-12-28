# Purpose: how many read, how many write? For four kinds of work: first calculated on paper (seconds of reading against seconds of writing per person), then tried out: 8 servers, all splits, how many people per second in time?
import numpy as np
from gpusim import GPU, work
from a111_1 import quality
from a111_2 import split
g = GPU(); KINDS = {"chat": (800, 200, 0.), "documents (RAG)": (4500, 250, 0.), "agent, 80% known": (14000, 150, .8), "writing stories": (200, 1200, 0.)}
def people(kind, rate, seed=0):
    i, o, c = KINDS[kind]; R = work(rate, 120, seed, inp=i, out=o, spread=.5)
    for r in R: r.cached = int(r.inp * c); r.left = r.inp - r.cached
    return R
def paper(kind): i, o, c = KINDS[kind]; m = np.exp(.125); read = i * m * (1 - c) * g.pt / g.flop; n = 60; write = o * m * g.step(0, n, n * (i * m + o * m / 2)) / n; return read, write          # server seconds per person; writing with 60 at the same time
def most(kind, P, D):
    a, b = .5, 80.
    for _ in range(7): m = (a * b) ** .5; a, b = (m, b) if quality(split(people(kind, m), P, D))[2] >= .9 else (a, m)
    return a
if __name__ == "__main__":
    print("kind of work       | reading | writing (server seconds per person) | on paper, of 8 | tried out: people/s with 1+7, 2+6, 3+5, 4+4, 5+3, 6+2")
    for k in KINDS: r, w = paper(k); M = [most(k, p, 8 - p) for p in range(1, 7)]; print(f"{k:18} | {r:7.3f} | {w:35.3f} | {max(1, 8 * r / (r + w)):.1f} read       | " + "  ".join(f"{'*' if m == max(M) else ''}{m:.0f}" for m in M))
