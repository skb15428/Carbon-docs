# Purpose: solution to the exercise: July has changed. Retrain, or only correct the level? The first two weeks of July are used to decide, the last two weeks to judge: ranking (AUC) and level (expected against real returns).
import numpy as np, pandas as pd, warnings
from sklearn.metrics import roc_auc_score as auc
from b18_1 import clean
from b18_2 import boost, data
from orders import make
warnings.filterwarnings("ignore")
if __name__ == "__main__":
    raw, X, y, old = data(); r = make(4000, seed=7, months=(7,), shift=True).drop_duplicates(); J = clean(r); early = (pd.to_datetime(r["ordered"], format="mixed", dayfirst=True).dt.day <= 14).values; J = J.drop(columns="month"); yj = r["returned"].values
    m = boost(X[old], y[old]); s0 = m.predict_proba(J)[:, 1]
    lo = np.log(s0 / (1 - s0)); shift = np.log(yj[early].mean() / (1 - yj[early].mean())) - np.log(s0[early].mean() / (1 - s0[early].mean())); s1 = 1 / (1 + np.exp(-(lo + shift)))          # only the level: add a constant to every log-odds
    n = boost(pd.concat([X, J[early]]), np.r_[y, yj[early]]); s2 = n.predict_proba(J)[:, 1]
    print(f"judged on the last two weeks of July ({(~early).sum()} orders, really {yj[~early].mean():.1%} returned):")
    for name, s in (("old model", s0), ("old model, level corrected", s1), ("retrained with early July", s2)): print(f"   {name:28} AUC {auc(yj[~early], s[~early]):.3f}   expects {s[~early].mean():.1%}")
    assert abs(s1[~early].mean() - yj[~early].mean()) < abs(s0[~early].mean() - yj[~early].mean()); print("everything right")
