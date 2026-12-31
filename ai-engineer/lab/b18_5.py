# Purpose: step 5: a drift check. July arrives: once as usual, once changed (a new city grows fast, prices up 20%, EMI becomes common). Which columns moved (PSI), does the model's average still match the real return rate, and does its ranking still hold?
import numpy as np, pandas as pd, warnings
from sklearn.metrics import roc_auc_score as auc
from b18_1 import clean
from b18_2 import boost, data
from orders import make
warnings.filterwarnings("ignore")
def psi(a, b, cat=False):          # population stability index: 0.1 = look, 0.25 = act
    if cat: A, B = a.value_counts(normalize=True), b.value_counts(normalize=True); k = A.index.union(B.index); p, q = A.reindex(k, fill_value=0) + 1e-4, B.reindex(k, fill_value=0) + 1e-4
    else: e = np.unique(np.nanquantile(a, np.linspace(0, 1, 11))); p, q = (np.histogram(np.clip(x[~np.isnan(x)], e[0], e[-1]), e)[0] / max((~np.isnan(x)).sum(), 1) + 1e-4 for x in (np.asarray(a, float), np.asarray(b, float)))
    return float(np.sum((q - p) * np.log(q / p)))
if __name__ == "__main__":
    raw, X, y, old = data(); m = boost(X[old], y[old]); base = X[old]
    for name, shift in (("July as usual", False), ("July changed", True)):
        r = make(4000, seed=7, months=(7,), shift=shift).drop_duplicates(); J = clean(r).drop(columns="month"); s = m.predict_proba(J)[:, 1]
        P = {c: psi(base[c], J[c], str(J[c].dtype) == "category") for c in J.columns}; top = sorted(P.items(), key=lambda x: -x[1])[:4]
        print(f"{name}: columns that moved most (PSI): " + ", ".join(f"{c} {v:.2f}" + (" ⚠" if v > .25 else "") for c, v in top))
        print(f"   the model expects {s.mean():.1%} returns, really {r['returned'].mean():.1%}; AUC {auc(r['returned'], s):.3f} (May–Jun: {auc(y[~old], m.predict_proba(X[~old])[:, 1]):.3f})\n")
