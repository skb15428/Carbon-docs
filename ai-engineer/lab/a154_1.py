# Purpose: “customers who bought this also bought …”. From nothing but purchases (no product text, no age) the program finds what somebody likes. Best-sellers, similar products, and matrix factorisation: how many of the 4 hidden purchases are among the 20 suggestions?
import numpy as np
from market import Market, recall, shuffled, split
def top(S, seen, k=20): S = S.copy(); np.put_along_axis(S, seen, -np.inf, 1); return np.argpartition(-S, k, 1)[:, :k]
def table(B, U, I): X = np.zeros((U, I), np.float32); np.put_along_axis(X, B, 1, 1); return X
def similar(X): n = np.sqrt(X.sum(0) + 5); return (X.T @ X) / np.outer(n, n)          # how often bought together, compared with how often at all
def factors(X, d=16, w=20, reg=10., rounds=6, seed=0):          # ALS: customers and products take turns, each is a small least-squares sum; a purchase weighs w times as much as “not bought”
    r = np.random.default_rng(seed); Q = r.normal(0, .1, (X.shape[1], d))
    def solve(Q, X): G = Q.T @ Q + reg * np.eye(d); return np.stack([np.linalg.solve(G + (w - 1) * Q[(j := np.flatnonzero(x))].T @ Q[j], w * Q[j].sum(0)) for x in X])
    for _ in range(rounds): P = solve(Q, X); Q = solve(P, X.T)
    return P, Q
if __name__ == "__main__":
    M = Market(); tr, te = split(shuffled(M.buys())); X = table(tr, M.U, M.I); S = similar(X); np.fill_diagonal(S, 0); P, Q = factors(X); print("way                              | of 4 hidden purchases among 20 suggestions | different products shown to all")
    for n, Z in (("chance", np.random.default_rng(0).random(X.shape)), ("best-sellers for everybody", np.tile(X.sum(0), (M.U, 1))), ("similar products", X @ S), ("matrix factorisation, 16 numbers", P @ Q.T), ("(who could read minds)", M.like)): t = top(Z, tr); print(f"{n:32} | {recall(t, te):42.1%} | {len(np.unique(t)):5} of 800")
    j = next(i for i, t in enumerate(M.text) if t.startswith("copper kettle")); near = np.argsort(-(Q @ Q[j]) / (np.linalg.norm(Q, axis=1) + 1e-6))[:7]; print(f"\nnearest to “{M.text[j]}” in the 16 numbers:", [M.text[i] for i in near if i != j][:5], "\nnobody told the program what copper is")
