# Purpose: who clicks thumbs up or down, and what does it do to the number? A simulation with 100,000 answers, 80% of them good. Then a comparison of two versions in which the thumbs prefer the wrong one, and the way out: ask a few people at random.
import numpy as np
r = np.random.default_rng(0); N = 100000
CLICK = {"good answer": .010, "bad answer": .060}          # assumption: annoyed people click six times as often as satisfied ones
def thumbs(quality, good=CLICK["good answer"], bad=CLICK["bad answer"], mistaken=.10, n=N):          # mistaken: a wrong answer that sounds right gets a thumb up
    g = r.random(n) < quality; c = r.random(n) < np.where(g, good, bad); up = np.where(g, True, r.random(n) < mistaken); return c.mean(), up[c].mean(), int(c.sum())
print("really good | clicked | thumbs up among the clicks"); [print(f"{q:11.0%} | {c:7.1%} | {u:.0%}") for q in (.60, .70, .80, .90, .95) for c, u, _ in [thumbs(q)]]
print("\nversion A: 80% good, sober. Version B: 74% good, very friendly: a smile gets more clicks on good answers, and more wrong ones are believed")
for n, a in (("A", dict(quality=.80)), ("B", dict(quality=.74, good=.022, mistaken=.35))): c, u, k = thumbs(**a); print(f"  {n}: really {a['quality']:.0%} good | thumbs up {u:.0%} of {k:,} clicks")
def asked(quality, n=1000, answers=.35, lean=1.3): g = r.random(n) < quality; s = r.random(n) < np.where(g, answers, min(1, answers * lean)); return s.sum(), g[s].mean()
print("\ninstead: ask 1,000 people drawn at random “Did that solve your problem?”, about a third reply"); [print(f"  {v}: {k} replies, {g:.0%} solved (really {q:.0%})") for v, q in (("A", .80), ("B", .74)) for k, g in [asked(q)]]
print("\nor a person reads 400 answers drawn at random:"); [print(f"  {v}: {x:.0%} (± {196 * (q * (1 - q) / 400) ** .5:.0f} points)") for v, q in (("A", .80), ("B", .74)) for x in [r.binomial(400, q) / 400]]
