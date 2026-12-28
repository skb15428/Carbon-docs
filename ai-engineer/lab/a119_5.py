# Purpose: how long may an answer be kept? Prices and stock change, rules hardly ever do. A week with 40,000 questions: how many hits, how many outdated answers, with different deadlines, and if a change throws out the right entries by itself?
import numpy as np
KIND = dict(rules=(.0005, .4), prices=(.02, .35), stock=(1.5, .25))          # changes per hour, share of the questions
def week(ttl, tags=False, n=40000, items=150, seed=0, jitter=0.):          # ttl: hours per kind
    r = np.random.default_rng(seed); T = np.sort(r.uniform(0, 168, n)); K = r.choice(3, n, p=[v[1] for v in KIND.values()]); p = 1 / np.arange(1, items + 1) ** .8; I = r.choice(items, n, p=p / p.sum()); names = list(KIND)
    change = {(k, i): np.sort(r.uniform(0, 168, r.poisson(KIND[names[k]][0] * 168))) for k in range(3) for i in range(items)}; ver = lambda k, i, t: int(np.searchsorted(change[k, i], t)); C = {}; hit = old = 0
    for t, k, i in zip(T, K, I):
        e = C.get((k, i)); h = ttl[names[k]]
        if e and t < e[0] + h and (not tags or e[1] == ver(k, i, t - .02)): hit += 1; old += e[1] != ver(k, i, t)          # tags: the change message throws the entry out, about a minute later
        else: C[k, i] = (t, ver(k, i, t))
    return hit / n, old / n
if __name__ == "__main__":
    print("a week, 40,000 questions: rules (change hardly ever), prices (every 2 days), stock (more than once an hour)\nkept for                                          | from the cache | outdated answers given")
    for n, k, g in (("1 hour, everything", dict(rules=1, prices=1, stock=1), False), ("24 hours, everything", dict(rules=24, prices=24, stock=24), False), ("a week, everything", dict(rules=168, prices=168, stock=168), False), ("rules a week, prices 1 h, stock 1 min", dict(rules=168, prices=1, stock=1 / 60), False), ("the same, stock not at all", dict(rules=168, prices=1, stock=0), False), ("a week, but a change throws the entry out", dict(rules=168, prices=168, stock=168), True)): a, b = week(k, g); print(f"{n:49} | {a:14.0%} | {b:.2%} ({b * 40000:,.0f})")
    r = np.random.default_rng(1); f = lambda j: np.bincount((3600 + r.uniform(0, 1, 5000) * j).astype(int), minlength=3601).max(); print(f"\n5,000 entries written at the start of the day, all for one hour: {f(1e-9):,} run out in the same second; with ± a few minutes of chance: at most {f(600)}")
