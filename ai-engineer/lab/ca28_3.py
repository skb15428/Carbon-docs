# Purpose: 2 payments in 1,000 are fraud. A program that always says “everything's fine” is right 99.8% of the time. So: which measure, how do you train with so few, and from what probability on do you stop something? In rupees, not in per cent.
import numpy as np
from pay import load, caught
from sklearn.ensemble import HistGradientBoostingClassifier as Trees
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score
X, F = load(); y = X[:, 6] > 0; tr = X[:, 0] < 40 * 86400; te = ~tr; amount = X[te, 3]
if __name__ == "__main__":
    print(f"“always honest”: right in {1 - y[te].mean():.2%}, fraud caught 0%\n\ntrained with                              | AUC (looks good) | precision, all in all | caught | guessed / real share of fraud"); r = np.random.default_rng(0); P = {}
    def go(n, idx, w=None, fix=1., c=15):
        m = Trees(max_iter=150, learning_rate=.08, max_leaf_nodes=c, class_weight=w, random_state=0).fit(F[idx], y[idx]); p = m.predict_proba(F[te])[:, 1]; p = p / (p + (1 - p) / fix); P[n] = p; print(f"{n:42}| {roc_auc_score(y[te], p):16.3f} | {average_precision_score(y[te], p):21.2f} | {caught(y[te], p):6.0%} | {p.mean() / y[te].mean():.1f}")
    I = np.where(tr)[0]; few = np.r_[I[y[I]], r.choice(I[~y[I]], int((~y[I]).sum() * .05), replace=False)]
    go("everything as it is", I); go("fraud counts 100 times", I, {0: 1, 1: 100}); go("only 5% of the honest ones", few); go("  … and calculated back", few, None, .05)
    p = P["  … and calculated back"]; bad = y[te]
    def bill(stop, ask=None): ask = np.zeros(len(bad), bool) if ask is None else ask & ~stop; lost = amount[bad & ~stop & ~ask].sum() + .1 * amount[bad & ask].sum(); angry = (stop & ~bad).sum() * 250 + (ask & ~bad).sum() * 12; return lost, angry, (stop & ~bad).sum(), (ask & ~bad).sum()          # an honest customer who's stopped costs ₹250 (gone, rings up), one who has to confirm ₹12
    print(f"\n20 days, {bad.sum()} frauds worth ₹{amount[bad].sum():,.0f}\nrule                                             | fraud that gets through ₹ | annoyed customers ₹ | together | honest: stopped, asked")
    for n, s, a in (("stop nothing", p > 2, None), ("stop over 50%", p > .5, None), ("stop over 5%", p > .05, None), ("stop if probability × amount > ₹250", p * amount > 250 * (1 - p), None), ("  + ask for the code if × amount > ₹15", (p > .5) & (p * amount * .1 > 250 * (1 - p)), p * amount * .9 > 12 * (1 - p))): l, g, c, d = bill(s, a); print(f"{n:49}| {l:24,.0f} | {g:19,.0f} | {l + g:8,.0f} | {c}, {d:,}")
