# Purpose: the offline exam says A, the customers say B. Why? The purchases in the log came about under the OLD recommendation: whoever's like the old one looks good. Three programs, two exams, and what really happens.
import numpy as np
from market import Market, shuffled
from a154_1 import factors, table, top
if __name__ == "__main__":
    M = Market(); r = np.random.default_rng(5); past = shuffled(M.buys(per=12, seed=8)); X = table(past, M.U, M.I); fame = X.sum(0) + r.random(M.I) * .1; P, Q = factors(X); taste = P @ Q.T; sims = {"A best-sellers, a bit of taste": np.log1p(fame) * .5 + taste * .6, "B taste": taste, "C taste, rare ones preferred": taste - .12 * np.log1p(fame)}
    shown = top(np.log1p(fame) * .5 + r.normal(0, .15, X.shape), past, 60)          # last month the old program was live: only what it showed could be bought
    def bought(shown, k=3, seed=0): g = np.random.default_rng(seed); L = np.take_along_axis(M.like, shown, 1) + g.gumbel(size=shown.shape); return np.take_along_axis(shown, np.argsort(-L, 1)[:, :k], 1)
    log, fair = bought(shown), bought(np.array([r.choice(M.I, 60, replace=False) for _ in range(M.U)]))          # fair: a slice in which chance decided what's shown
    hit = lambda T, te: np.mean([len(set(a) & set(b)) / len(b) for a, b in zip(T, te)]); rows = []
    for n, S in sims.items(): T = top(S, past, 20); rows.append((n, hit(T, log), hit(T, fair), (1 / (1 + np.exp(-(np.take_along_axis(M.like, T, 1) - 4)))).sum(1).mean()))
    print("program                        | exam on the old log | exam on the random slice | live: purchases per customer"); [print(f"{n:30} | {a:19.1%} | {b:24.1%} | {c:.2f}") for n, a, b, c in rows]
    best = lambda i: max(rows, key=lambda x: x[i])[0][0]; print(f"\nthe log prefers {best(1)}, the random slice {best(2)}, the customers {best(3)}. Offline exams are for throwing out bad ideas; the A/B test decides (topic 97)")
