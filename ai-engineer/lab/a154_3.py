# Purpose: nobody can judge 1 million products thoroughly in 100 ms. So a funnel: find 200 quickly, judge these 200 carefully, tidy up the last 10. What does each stage bring, and what would it cost without the funnel?
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from market import Market, shuffled, split
from a154_1 import factors, table, top
def order(S, C): return np.take_along_axis(C, np.argsort(-np.take_along_axis(S, C, 1), 1), 1)
def ndcg(L, te, k=10): g = 1 / np.log2(np.arange(k) + 2); return np.mean([sum(g[i] for i, x in enumerate(a[:k]) if x in set(b)) / g[:min(k, len(b))].sum() for a, b in zip(L, te)])
if __name__ == "__main__":
    M = Market(); B = shuffled(M.buys()); tr, te = split(B); X = table(tr, M.U, M.I); P, Q = factors(X); S = P @ Q.T; C = order(S, top(S, tr, 100)); pop = np.log1p(X.sum(0))
    hist = lambda f, n: np.stack([np.bincount(f[a], minlength=n) for a in tr]) / tr.shape[1]; K, ST, US = hist(M.kind, 20), hist(M.style, 6), hist(M.use, 5)          # what share of his purchases were kettles, were copper, were for large families
    feats = lambda u, c: np.c_[S[u, c], pop[c], K[u, M.kind[c]], ST[u, M.style[c]], US[u, M.use[c]]]
    U = np.arange(M.U); learn, exam = U < 2500, U >= 2500; u = np.repeat(U, 100); c = C.ravel(); y = np.array([x in set(b) for a, b in zip(C, te) for x in a]); F = feats(u, c); m = HistGradientBoostingClassifier(max_iter=120, learning_rate=.06, random_state=0).fit(F[learn[u]], y[learn[u]]); R = np.full(S.shape, -9.); R[u, c] = m.predict_proba(F)[:, 1]; L = order(R, C)
    def mixed(L, most=2):          # at most two of each kind among the ten
        out = []
        for a in L:
            n, keep, rest = {}, [], []
            for x in a: k = M.kind[x]; (keep if n.get(k, 0) < most else rest).append(x); n[k] = n.get(k, 0) + 1
            out.append((keep + rest)[:10])
        return np.array(out)
    kinds = lambda L: np.mean([len(set(M.kind[a[:10]])) for a in L]); print("the first 10                          | nDCG (right ones at the top) | different kinds of product")
    for n, Z in (("1. found (vectors)", C), ("2. + judged carefully (5 inputs)", L), ("3. + tidied up: 2 per kind at most", mixed(L))): print(f"{n:37} | {ndcg(Z[exam], te[exam]):28.3f} | {kinds(Z[exam]):.1f}")
    print("\ntime for 1 million products: look at each carefully, 0.02 ms each: 20 s. Funnel: find 1 ms + 200 × 0.02 ms + tidy up 1 ms = 6 ms")
