# Purpose: solution to the exercise: make your own 4-bit table. 16 values at even distances against 16 that lie close together where most weights are. On bell-shaped numbers and on the weights of a model with a few outliers.
import numpy as np
from statistics import NormalDist
def even(k=16): return np.linspace(-1, 1, k)
def bell(k=16): p = np.linspace(.03, .97, k); z = np.array([NormalDist().inv_cdf(x) for x in p]); return z / z.max()          # equal shares of the numbers per value
def squeeze(w, grid, group=64):          # each group of 64 has a scale of its own: its largest number
    g = w.reshape(-1, group); s = np.abs(g).max(1, keepdims=True); s[s == 0] = 1; i = np.abs(g[..., None] / s[..., None] - grid).argmin(-1); return (grid[i] * s).reshape(w.shape), i.astype(np.uint8)
def error(w, grid, **k): return float(np.linalg.norm(squeeze(w, grid, **k)[0] - w) / np.linalg.norm(w))
if __name__ == "__main__":
    r = np.random.default_rng(0); W = {"bell-shaped": r.normal(size=64_000), "with outliers": np.where(r.random(64_000) < .002, r.normal(size=64_000) * 12, r.normal(size=64_000)), "all equally often": r.uniform(-1, 1, 64_000)}
    print("weights             | even steps | bell table | bell, groups of 1,000"); [print(f"{n:19} | {error(w, even()):10.1%} | {error(w, bell()):10.1%} | {error(w, bell(), group=1000):.1%}") for n, w in W.items()]
    assert error(W["bell-shaped"], bell()) < error(W["bell-shaped"], even()) and error(W["all equally often"], even()) < error(W["all equally often"], bell()) and squeeze(W["bell-shaped"], bell())[1].max() <= 15
