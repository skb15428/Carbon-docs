# Purpose: which 100 of 10,000 questions go into the set? A week's traffic with very unequal kinds. Drawn blindly, or a fixed number from each kind: which kinds are missing, how exactly is the weakest one measured, and is the total still right?
import numpy as np
rng = np.random.default_rng(1); KIND = {"where is my parcel": (.38, .92), "returns": (.21, .85), "delivery times": (.14, .88), "error codes": (.09, .80), "invoice": (.07, .90), "spare parts": (.05, .70), "gift cards": (.03, .60), "companies": (.018, .55), "safety": (.007, .75), "data and deletion": (.005, .40)}       # share, and how often the assistant is right (both assumed)
names = list(KIND); p = np.array([KIND[k][0] for k in names]); acc = np.array([KIND[k][1] for k in names]); true = float(p @ acc); W = rng.choice(len(p), 10_000, p=p); OK = rng.random(10_000) < acc[W]
def draw(way, n=100):
    if way == "blindly": return rng.choice(10_000, n, replace=False)
    if way == "10 of each kind": return np.concatenate([rng.choice(np.flatnonzero(W == k), n // len(p), replace=False) for k in range(len(p))])
    q = np.maximum(5, np.round(50 * p)).astype(int); q[0] += n - q.sum(); return np.concatenate([rng.choice(np.flatnonzero(W == k), q[k], replace=False) for k in range(len(p))])           # half by share, but at least 5 of each
real = np.bincount(W, minlength=len(p)) / 10_000; print(f"10,000 questions, really right: {OK.mean():.0%}\n{'100 drawn':34} kinds missing | total measured (90% of draws) | weighted by traffic")
for way in ("blindly", "10 of each kind", "at least 5 of each, rest by share"):
    miss, tot, wtd = [], [], []
    for _ in range(2000):
        i = draw(way); c = np.bincount(W[i], minlength=len(p)); a = np.array([OK[i][W[i] == k].mean() if c[k] else np.nan for k in range(len(p))]); miss.append((c == 0).sum()); tot.append(OK[i].mean()); wtd.append(np.nansum(a * real) / real[c > 0].sum())
    f = lambda x: f"{np.mean(x):.0%} ({np.quantile(x, .05):.0%} to {np.quantile(x, .95):.0%})"; print(f"{way:34} {np.mean(miss):13.1f} | {f(tot):29} | {f(wtd)}")
i = [rng.choice(10_000, 100, replace=False) for _ in range(2000)]; print(f"drawn blindly, 100 of them contain no question about safety in {np.mean([(W[x] == names.index('safety')).sum() == 0 for x in i]):.0%} of cases, about data and deletion in {np.mean([(W[x] == names.index('data and deletion')).sum() == 0 for x in i]):.0%}")
