# Purpose: solution to the exercise: softmax regression for ten digits, only NumPy: small batches, early stopping, and a table of what gets mixed up.
import numpy as np
from b2_4 import cross_entropy, gradient, softmax
class Softmax:
    def __init__(s, classes, lr=.1, l2=1e-3, batch=64, patience=10, seed=0): s.k, s.lr, s.l2, s.batch, s.patience, s.r = classes, lr, l2, batch, patience, np.random.default_rng(seed)
    def fit(s, X, y, rounds=500):
        p = s.r.permutation(len(X)); v = p[:len(X) // 5]; t = p[len(X) // 5:]; s.m, s.s = X[t].mean(0), X[t].std(0) + 1e-6; Z = (X - s.m) / s.s; s.W, s.b = np.zeros((X.shape[1], s.k)), np.zeros(s.k); best, since = (np.inf, None), 0; s.log = []
        for e in range(rounds):
            q = s.r.permutation(t)
            for i in range(0, len(q), s.batch): j = q[i:i + s.batch]; g = gradient(Z[j] @ s.W + s.b, y[j]); s.W -= s.lr * (Z[j].T @ g + s.l2 * s.W); s.b -= s.lr * g.sum(0)
            l = cross_entropy(Z[v] @ s.W + s.b, y[v]); s.log.append(l)
            if l < best[0] - 1e-5: best, since = (l, (s.W.copy(), s.b.copy())), 0
            else: since += 1
            if since >= s.patience: break
        s.W, s.b = best[1]; return s
    def proba(s, X): return softmax((X - s.m) / s.s @ s.W + s.b)
    def predict(s, X): return s.proba(X).argmax(1)
def confusion(y, p, k): return np.bincount(y * k + p, minlength=k * k).reshape(k, k)
if __name__ == "__main__":
    from sklearn.datasets import load_digits; from sklearn.linear_model import LogisticRegression
    X, y = load_digits(return_X_y=True); p = np.random.default_rng(0).permutation(len(X)); X, y = X[p], y[p]; M = Softmax(10).fit(X[:1200], y[:1200]); q = M.predict(X[1200:]); a = np.mean(q == y[1200:]); sk = LogisticRegression(max_iter=2000).fit((X[:1200] - M.m) / M.s, y[:1200]).score((X[1200:] - M.m) / M.s, y[1200:]); print(f"stopped after {len(M.log)} rounds, exam loss {M.log[0]:.3f} → {min(M.log):.3f}; right on new digits {a:.1%} (scikit-learn {sk:.1%})")
    K = confusion(y[1200:], q, 10); assert K.sum() == 597 and np.trace(K) == round(a * 597); K2 = K.copy(); np.fill_diagonal(K2, 0); w = np.argsort(-K2.ravel())[:3]; print("most often mixed up (true → said):", ", ".join(f"{i // 10} → {i % 10} ({K2.ravel()[i]}×)" for i in w))
    P = M.proba(X[1200:]); assert np.allclose(P.sum(1), 1) and np.isfinite(cross_entropy(X * 1e4 @ M.W, y)) and a > .93 and abs(np.log(10) - cross_entropy(np.zeros((9, 10)), y[:9])) < 1e-12; print("everything right")
