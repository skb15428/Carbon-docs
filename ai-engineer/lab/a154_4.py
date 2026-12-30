# Purpose: new products and new customers. The matrix has never seen them. For products the text helps: we learn how a text becomes the 16 numbers. For customers: how many purchases until the suggestions are better than the best-seller list?
import numpy as np
from lab import embed
from market import Market, recall, shuffled, split
from a154_1 import factors, table, top
if __name__ == "__main__":
    M = Market(); B = shuffled(M.buys()); r = np.random.default_rng(3); new = r.choice(M.I, 80, replace=False); fresh = np.isin(np.arange(M.I), new); X = table(B, M.U, M.I); Xk = X.copy(); Xk[:, fresh] = 0; P, Q = factors(Xk); E = embed(M.text)
    A = E[~fresh] - E[~fresh].mean(0); W = np.linalg.solve(A.T @ A + .5 * np.eye(E.shape[1]), A.T @ (Q[~fresh] - Q[~fresh].mean(0))); G = (E - E[~fresh].mean(0)) @ W + Q[~fresh].mean(0)          # text → 16 numbers, learnt from the old products
    has = X[:, fresh].sum(1) >= 1; hit = lambda S: np.mean([X[u, new[np.argsort(-S[u, new])[:5]]].sum() / min(5, X[u, new].sum()) for u in np.flatnonzero(has)]); print("80 products that came in today: who will buy which of them? (right ones among the first 5 of 80)"); [print(f"   {n:40} {hit(S):.0%}") for n, S in (("matrix alone (knows nothing about them)", r.random(X.shape)), ("text → 16 numbers", P @ G.T), ("matrix with purchases (in a few weeks)", (lambda p, q: p @ q.T)(*factors(X))))]
    tr, te = split(B); P, Q = factors(table(tr, M.U, M.I)); pop = np.tile(table(tr, M.U, M.I).sum(0), (M.U, 1)); GQ = Q.T @ Q + 10 * np.eye(16); print("\na new customer after … purchases: hidden purchases found among 20 suggestions"); print(f"    0: {recall(top(pop, tr[:, :1]), te):.0%}   (best-sellers, there's nothing better yet)")
    for k in (1, 2, 5, 10, 20): p = np.stack([np.linalg.solve(GQ + 19 * Q[h].T @ Q[h], 20 * Q[h].sum(0)) for h in tr[:, :k]]); print(f"   {k:2}: {recall(top(p @ Q.T, tr[:, :k]), te):.0%}")
