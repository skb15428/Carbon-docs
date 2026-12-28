# Purpose: why do agents get so expensive? At every step they read everything so far again. Cost of a task by number of steps, with the beginning kept by the provider, with tidying up, and what a limit per task would have saved.
import numpy as np
def task(steps, start=6000, result=1500, out=200, cache=False, keep=None):          # start: rules and tools; result: what a tool returns per step; keep: only the last so many results in full, older ones as a line of 60 tokens
    rs = tok = 0.; prev = 0
    for k in range(steps):
        full = k if keep is None else min(k, keep); hist = full * (result + out) + (k - full) * 60; n = start + hist; tok += n; known = min(prev, n) if cache and keep is None else (start if cache and k else 0); rs += (known * 8 + (n - known) * (100 if cache else 80) + out * 400) / 1e6; prev = n          # written into the cache: 1.25 times the price
    return rs, tok
if __name__ == "__main__":
    print("steps | tokens read | ₹ without anything | beginning kept | only the last 5 results | both"); [print(f"{s:5} | {task(s)[1]:11,.0f} | {task(s)[0]:18.2f} | {task(s, cache=True)[0]:14.2f} | {task(s, keep=5)[0]:23.2f} | {task(s, cache=True, keep=5)[0]:.2f}") for s in (5, 10, 20, 50, 100)]
    r = np.random.default_rng(0); S = np.where(r.random(5000) < .03, 200, r.poisson(9, 5000) + 2); solved = np.where(S == 200, 0, 1); C = {s: task(int(s), cache=True)[0] for s in set(S)}; c = np.array([C[s] for s in S]); print(f"\n5,000 tasks, 3% get stuck and run up to the limit of 200 steps: they cost {c[S == 200].sum() / c.sum():.0%} of everything\nlimit per task | ₹ for all | solved")
    for lim in (200, 60, 30, 20, 12): x = np.array([task(min(int(s), lim), cache=True)[0] for s in S]); print(f"{lim:4} steps     | {x.sum():9,.0f} | {(solved & (S <= lim)).mean():.1%}")
