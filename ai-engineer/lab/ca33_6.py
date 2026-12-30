# Purpose: two real break-ins a month, half a year of data: twelve cases. How do you prove that it works, and with new kinds too? Practise: break in yourself, every week, with kinds that weren't there when it was tuned. And count honestly how little twelve cases say.
import numpy as np
from scipy.stats import beta
import soc
from soc import *
def test(seed, lim=34, attacks=16, slow=0):
    import ca33_3 as A, ca33_4 as B
    F = load(seed, attacks=attacks, slow=slow)
    for M in (A, B): M.F, M.k, M.p, M.a, M.t = F, F.X[:, 1].astype(int), F.X[:, 2].astype(int), F.X[:, 4].astype(int), F.X[:, 0]
    W = np.where(F.X[:, 0] >= 7 * DAY)[0]; A.W = B.W = W; G = B.link([i for i in W if F.odd[i] > 7], "without busy nodes"); S = [(B.worth(X), X) for X in G]; first = {}
    for j in F.job:
        best = None
        for s, X in S:
            if s > lim and any(B.a[i] == j for i in X):
                T = sorted(X, key=lambda i: B.t[i])          # at what moment was the story over the limit for the first time?
                for n in range(1, len(T) + 1):
                    if len({B.k[i] for i in T[:n] if B.a[i] == j}) >= 2 and B.worth(T[:n]) > lim: q = (B.t[T[n - 1]] - F.job[j]["t"][0]) / H; best = q if best is None else min(best, q); break
        first[j] = best
    return F, first, sum(s > lim and not any(B.a[i] for i in X) for s, X in S) / 7
if __name__ == "__main__":
    R = [test(0)] + [test(s, attacks=20, slow=4) for s in (1, 2, 3)]; rows = defaultdict(list); left = []; 
    for n, (F, first, fa) in enumerate(R):
        for j, x in first.items(): g = F.job[j]; rows["tuned on this firm" if n == 0 else "three other firms", "all"].append(x is not None); rows["three other firms", g["kind"]].append(x is not None) if n else 0; rows["three other firms", "new kind: slow, with ordinary means" if g.get("slow") else "quiet" if g["quiet"] else "loud"].append(x is not None) if n else 0; left.append((x, (g["t"][1] - g["t"][0]) / H)) if n and x is not None else 0
    print("break-ins found                                       | found | 95% sure it's between"); [print(f"{' · '.join(key):54}| {sum(v):2} of {len(v)} | {beta.ppf(.025, sum(v) + .5, len(v) - sum(v) + .5):.0%} and {beta.ppf(.975, sum(v) + .5, len(v) - sum(v) + .5):.0%}") for key, v in rows.items()]
    print(f"false alarms a day: tuned {R[0][2]:.1f}, other firms {np.mean([x[2] for x in R[1:]]):.1f}\nhow early? half of them found after {np.median([x for x, _ in left]):.0f} hours; from the first step to the last the break-in took {np.median([y for _, y in left]):.0f} hours; before the end: {np.mean([x < y for x, y in left]):.0%}")
    print("\nhow many practice break-ins do you need to say “at least 80%”?  " + " | ".join(f"{n} of {n} → at least {.05 ** (1 / n):.0%}" for n in (3, 12, 14, 50))); print("the same with one missed: " + " | ".join(f"{n - 1} of {n} → at least {beta.ppf(.05, n - 1, 2):.0%}" for n in (12, 22, 50)))
