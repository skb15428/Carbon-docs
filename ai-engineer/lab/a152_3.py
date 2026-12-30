# Purpose: three ways to try out a new model without hurting anybody: shadow (computes along, nobody sees it), canary (5% get it), champion against challenger (half and half, for weeks). The new one's worse for 1 group in 10. What does each way see, after how many days, and how many customers were hurt?
import numpy as np
def day(r, n=4000): return r.random(n) < .1          # a tenth are business customers
def trial(kind, seed, days=60):
    r = np.random.default_rng(seed); hurt = 0; A, B = [[0, 0], [0, 0]], [[0, 0], [0, 0]]          # per group: right, all
    for d in range(1, days + 1):
        g = day(r); share = {"shadow": 1., "canary": .05, "half": .5}[kind]; new = r.random(len(g)) < share; ok_new = r.random(len(g)) < np.where(g, .72, .84); ok_old = r.random(len(g)) < np.where(g, .80, .82); hurt += 0 if kind == "shadow" else int((new & g & ~ok_new & ok_old).sum())
        for k in (0, 1):
            w = g == bool(k); a, b = (w, w) if kind == "shadow" else (w & ~new, w & new); A[k][0] += ok_old[a].sum(); A[k][1] += a.sum(); B[k][0] += ok_new[b].sum(); B[k][1] += b.sum()
        if d > (30 if kind == "shadow" else 0) or True:
            p, q = A[1][0] / A[1][1], B[1][0] / max(1, B[1][1]); se = (p * (1 - p) / A[1][1] + q * (1 - q) / max(1, B[1][1])) ** .5
            if q - p < -3.5 * se and B[1][1] > 100: return d, hurt
    return days, hurt
if __name__ == "__main__":
    print("way                       | notices the group after | customers hurt until then | sees real reactions?")
    for n, k, s in (("shadow, all requests", "shadow", "no"), ("canary, 5%", "canary", "yes"), ("champion/challenger 50:50", "half", "yes")): R = np.array([trial(k, i) for i in range(200)]); print(f"{n:25} | {np.median(R[:, 0]):18.0f} days | {np.median(R[:, 1]):25,.0f} | {s}")
    print("\nsimply over all customers the new one looks better: ", f"{.9 * .84 + .1 * .72:.1%} against {.9 * .82 + .1 * .80:.1%}. Only the look at each group shows it")
