# Purpose: one in fifty calls is four times as slow. Send a second one after a while and take whichever is there first? How much does it help the slowest, and what does it cost?
import numpy as np
from steps import draw
def hedge(after, n=200000, seed=0):
    r = np.random.default_rng(seed); a, b = draw("first token", r, n), draw("first token", r, n)
    if after is None: return a, 0.
    two = a > after; return np.where(two, np.minimum(a, after + b), a), two.mean()
if __name__ == "__main__":
    q = np.quantile(hedge(None)[0], [.5, .9, .95, .99]); print("first token of one call: " + ", ".join(f"{n} {x:.2f} s" for n, x in zip(("middle", "slowest 10%", "5%", "1%"), q))); print("\nsecond call after …   | middle | slowest 5% | slowest 1% | slowest 0.1% | additional calls")
    for n, w in (("never", None), ("at once", 0.), (f"{q[1]:.1f} s (slowest 10%)", q[1]), (f"{q[2]:.1f} s (slowest 5%)", q[2]), (f"{q[3]:.1f} s (slowest 1%)", q[3])): x, e = hedge(w); m = np.quantile(x, [.5, .95, .99, .999]); print(f"{n:21} | {m[0]:4.2f} s | {m[1]:8.2f} s | {m[2]:8.2f} s | {m[3]:10.2f} s | {e:.0%}")
    n = 20; r = np.random.default_rng(1); a = draw("first token", r, (20000, n)).max(1); b = np.stack([hedge(q[2], 20000, s)[0] for s in range(n)], 1).max(1); print(f"\nan agent with {n} steps meets a slow one in {np.mean(a > q[3]):.0%} of its tasks (longer than {q[3]:.1f} s), with a second call in {np.mean(b > q[3]):.0%}")
