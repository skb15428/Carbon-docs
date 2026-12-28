# Purpose: when is it not worth it? The same comparison with few servers, with short questions, and with a promise that's less strict. Best combined setting against best split.
from gpusim import work
from a111_1 import quality
from a111_2 import split, together
def best(n, rate, inp, out, t0, gap):
    W = lambda: sorted(work(rate, 150, 0, inp=inp, out=out, spread=.5), key=lambda r: r.t); a = max((quality(together(W(), n, c), t0, gap)[2], f"portion {c or 'all'}") for c in (256, 512, 1024, 2048, None)); b = max(((quality(split(W(), p, n - p), t0, gap)[2], f"{p}+{n - p}") for p in range(1, n)), default=(0, "–")); return a, b
if __name__ == "__main__":
    print(f"{'situation':58} | together     | split")
    for t, k in (("8 servers, 4,000-token questions, strict (1 s, 60 ms)", (8, 14, 3500, 200, 1., .06)), ("the same with a loose promise (3 s, 300 ms)", (8, 14, 3500, 200, 3., .3)), ("8 servers, short questions (300 tokens), strict", (8, 24, 300, 200, 1., .06)), ("2 servers, 4,000-token questions, strict", (2, 3.5, 3500, 200, 1., .06)), ("8 servers, hardly anybody there (2 people/s), strict", (8, 2, 3500, 200, 1., .06))): a, b = best(*k); print(f"{t:58} | {a[0]:4.0%} {a[1]:12} | {b[0]:4.0%} {b[1]}")
