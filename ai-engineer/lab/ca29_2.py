# Purpose: a dictionary “name → place” for five billion names would itself be 200 GB. The trick: calculate the place from the name and don't keep a dictionary. Now and then two names share a drawer. How small may the cupboard be before it hurts?
import numpy as np
from ads import Net, FTRL, buckets, run, ne
if __name__ == "__main__":
    N = Net(); X = N.names(N.u, N.a, N.g, N.t); te = N.t >= 10; all_ = sum(len(np.unique(x)) for x in X.T); base = None; print(f"{all_:,} different names\n\ndrawers           | names per drawer | mistake | against the largest | memory of the weights | two places per name")
    for b in (24, 22, 20, 18, 16, 14):
        e = ne(N.y[te], run(N, buckets(X, b), FTRL(b))[te]); base = base or e; I2 = np.concatenate([buckets(X, b - 1), buckets(X, b - 1, 1) + (1 << (b - 1))], 1); e2 = ne(N.y[te], run(N, I2, FTRL(b, a=.05))[te]); print(f"2^{b} = {1 << b:>10,} | {all_ / (1 << b):16.1f} | {e:.4f}  | {(e - base) / (1 - base):+19.1%} | {(1 << b) * 8 / 1e6:18.1f} MB | {e2:.4f}")
    I = buckets(X, 18); from collections import defaultdict
    _, inv, c = np.unique(X[:, 1], return_inverse=True, return_counts=True); top = np.argsort(-c)[:200]; d = {}; [d.setdefault(int(i), set()).add(int(x)) for i, x in zip(I[:300_000].ravel(), (X[:300_000] + np.arange(12) * 10 ** 13).ravel())]; ad_ids = np.unique(X[:, 1])[top]; share = np.mean([len(d.get(int(buckets(np.array([[0, a]]), 18)[0, 1]), {0})) > 1 for a in ad_ids]); print(f"\nwith 2^18 drawers {share:.0%} of the 200 most frequent ads share theirs with somebody (counted over the first 300,000). Mostly with names that turn up once")
    n = 5e9; print(f"\n5 billion names: dictionary (8 bytes name + 8 place + 40% air) {n * 16 * 1.4 / 1e9:.0f} GB + weights {n * 8 / 1e9:.0f} GB | drawers 2^32: only {2 ** 32 * 8 / 1e9:.0f} GB, 2^30: {2 ** 30 * 8 / 1e9:.0f} GB")
