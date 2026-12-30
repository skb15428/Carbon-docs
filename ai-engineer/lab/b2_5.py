# Purpose: precision, recall and AUC by hand. AUC once as a picture (area) and once as a question (does the guilty one get more points than the innocent one?), with equal points counted correctly.
import numpy as np, time
def prec_rec(y, yes): tp = np.sum(yes & (y == 1)); return tp / max(yes.sum(), 1), tp / max((y == 1).sum(), 1)
def auc_pairs(y, s): a, b = s[y == 1], s[y == 0]; d = a[:, None] - b[None]; return np.mean((d > 0) + .5 * (d == 0))          # all pairs: understandable, but n × m
def ranks(s):          # equal values share the middle place
    o = np.argsort(s, kind="stable"); t = s[o]; first = np.r_[True, t[1:] != t[:-1]]; g = np.cumsum(first) - 1; start = np.flatnonzero(first); end = np.r_[start[1:], len(s)]; out = np.empty(len(s)); out[o] = ((start + end + 1) / 2)[g]; return out
def auc(y, s): p = (y == 1).sum(); n = len(y) - p; return (ranks(s)[y == 1].sum() - p * (p + 1) / 2) / (p * n)          # the same through places: one sort
def average_precision(y, s):
    o = np.argsort(-s, kind="stable"); h = y[o] == 1; t = s[o]; last = np.r_[t[1:] != t[:-1], True]; tp = np.cumsum(h)[last]; k = np.flatnonzero(last) + 1; return np.sum(np.diff(np.r_[0, tp]) * tp / k) / h.sum()
if __name__ == "__main__":
    from sklearn.metrics import average_precision_score, roc_auc_score
    y = np.array([1, 0, 1, 1, 0, 0, 0, 0]); s = np.array([.9, .8, .7, .4, .4, .3, .2, .1]); print("eight orders, three fraudulent:"); [print(f"   from {t} points: precision {prec_rec(y, s >= t)[0]:.0%}, recall {prec_rec(y, s >= t)[1]:.0%}") for t in (.9, .7, .4, .1)]; print(f"   AUC = {auc_pairs(y, s) * 15:g} of 15 pairs in the right order = {auc(y, s):.4f}")
    r = np.random.default_rng(0); bad = 0
    for i in range(300): n = r.integers(5, 200); Y = r.integers(0, 2, n); Y[:2] = 0, 1; q = np.round(r.random(n) + .3 * Y, r.integers(1, 6)); bad += abs(auc(Y, q) - roc_auc_score(Y, q)) > 1e-12 or abs(auc_pairs(Y, q) - auc(Y, q)) > 1e-12 or abs(average_precision(Y, q) - average_precision_score(Y, q)) > 1e-12
    print(f"\n300 random cases with many equal values against scikit-learn: {bad} different"); naive = lambda y, s: (np.argsort(np.argsort(s))[y == 1].sum() + (y == 1).sum() - (y == 1).sum() * ((y == 1).sum() + 1) / 2) / ((y == 1).sum() * (y == 0).sum()); Y = np.r_[np.zeros(500), np.ones(500)].astype(int); print(f"a model that gives everyone the same points: AUC {auc(Y, np.zeros(1000)):.2f}, with argsort twice and no thought for equal ones {naive(Y, np.zeros(1000)):.2f}")
    N = 200_000; Y = (r.random(N) < .001).astype(int); q = r.normal(size=N) + 2.5 * Y; p, rc = prec_rec(Y, q > 2.5); print(f"\n1 in 1,000 is a fraud: AUC {auc(Y, q):.3f}, sounds excellent. But if you stop everything over 2.5: precision {p:.0%}, recall {rc:.0%}; average precision {average_precision(Y, q):.2f}"); t = time.perf_counter(); auc(Y, q); t1 = time.perf_counter() - t; print(f"200,000 rows: {t1 * 1000:.0f} ms through places; all pairs would be {Y.sum() * (N - Y.sum()):,}")
