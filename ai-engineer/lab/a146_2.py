# Purpose: before you touch anything: how good is it today, and how much does it vary by itself? The old model against itself gives the noise. Only what's larger than that counts as a difference.
import numpy as np
SLICE = {"orders": (.45, .95), "returns": (.25, .90), "technology": (.20, .82), "angry customers": (.10, .74)}          # share, right with the old model
def exam(p, n=400, seed=0, luck=.12):          # each case has a difficulty of its own; on 12% of them the same model says something different the second time
    r = np.random.default_rng(7); g = r.choice(4, n, p=[v[0] for v in SLICE.values()]); base = r.random(n) < np.array([v[1] for v in SLICE.values()])[g] + p[g]; q = np.random.default_rng(seed + 100); redo = q.random(n) < luck; return g, np.where(redo, q.random(n) < .75, base)
if __name__ == "__main__":
    zero = np.zeros(4); R = [exam(zero, seed=s)[1].mean() for s in range(20)]; print(f"the old model, the same 400 cases, 20 times: {min(R):.1%} to {max(R):.1%}, spread ±{2 * np.std(R):.1%}\n→ a “new model +1%” is noise here\n")
    g, a = exam(zero); new = np.array([.03, .02, .06, -.16]); _, b = exam(new, seed=3); print("group            | cases | old | new"); [print(f"{k:16} | {(g == i).sum():5} | {a[g == i].mean():.0%} | {b[g == i].mean():.0%}{'   ← worse' if b[g == i].mean() < a[g == i].mean() - .05 else ''}") for i, k in enumerate(SLICE)]; print(f"{'altogether':16} | {len(g):5} | {a.mean():.0%} | {b.mean():.0%}\n\npart of the baseline as well: length, format errors, refusals, seconds, ₹ per answer. Otherwise you'll argue about them later")
