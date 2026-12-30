# Purpose: the most valuable features aren't numbers but names: this person, this ad, this page, this person × this subject. There are billions of them, and most turn up once. What do they bring, and how do you throw away the ones that bring nothing?
import numpy as np, time
from ads import Net, FTRL, buckets, run, ne, FIELDS
if __name__ == "__main__":
    N = Net(); X = N.names(N.u, N.a, N.g, N.t); te = N.t >= 10; print(f"{N.n:,} shown ads, {N.y.mean():.2%} clicked on\n\nname               | different ones | seen only once")
    for f, x in zip(FIELDS, X.T): _, c = np.unique(x, return_counts=True); print(f"{f:19}| {len(c):14,} | {(c == 1).mean():.0%}")
    print("\nthe model knows …                     | mistake (1 = always the average) | of the possible improvement"); best = ne(N.y[te], N.p[te])
    for n, F in (("only hour, device, city", [5, 6, 7]), ("+ subject, page", [3, 4, 5, 6, 7]), ("+ ad, advertiser", [1, 2, 3, 4, 5, 6, 7]), ("+ person", list(range(8))), ("+ person × subject, page × subject", list(range(10))), ("+ person × ad, ad × device", list(range(12)))): p = run(N, buckets(X[:, F] , 24), FTRL(24)); e = ne(N.y[te], p[te]); print(f"{n:38}| {e:32.4f} | {(1 - e) / (1 - best):.0%}")
    print(f"(true probability, nobody can do better)| {best:31.4f} | 100%\n\nhow many weights are left? (all 12 names)"); I = buckets(X, 24)
    for l in (0., .6, 2., 5.): m = FTRL(24, l1=l); p = run(N, I, m); u = (m.n > 0).sum(); w = (np.abs(m.z) > l) & (m.n > 0); print(f"   threshold {l:3}: {u:,} names seen, {w.sum():9,} weights not 0 ({w.sum() / u:4.0%}), mistake {ne(N.y[te], p[te]):.4f}")
