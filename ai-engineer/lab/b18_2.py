# Purpose: step 2: a baseline first, then boosting. Trained on January to April, tested on May and June, the way it will be used. Compared with a random split, and with the column that gives the answer away.
import numpy as np, lightgbm as lgb, warnings
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score as ap, roc_auc_score as auc
from b18_1 import clean
from orders import make
warnings.filterwarnings("ignore")
def data():
    raw = make().drop_duplicates(); X = clean(raw); y = raw["returned"].values; old = X["month"] <= 4; return raw, X.drop(columns="month"), y, old.values
def top10(y, s): k = len(s) // 10; return y[np.argsort(-s)[:k]].mean()          # of the 10% the model finds riskiest, how many really come back?
def boost(Xa, ya, seed=0): return lgb.LGBMClassifier(n_estimators=300, learning_rate=.05, num_leaves=31, min_child_samples=40, subsample=.8, subsample_freq=1, colsample_bytree=.8, random_state=seed, verbose=-1).fit(Xa, ya)
def report(name, y, s): print(f"{name:34} AUC {auc(y, s):.3f}   PR-AUC {ap(y, s):.3f}   returns among the riskiest 10%: {top10(y, s):.0%}")
if __name__ == "__main__":
    raw, X, y, old = data(); print(f"trained on Jan–Apr: {old.sum():,} orders, tested on May–Jun: {(~old).sum():,}; returned overall {y.mean():.1%}\n")
    report("always the average", y[~old], np.full((~old).sum(), y[old].mean()))
    num = X.select_dtypes("number").fillna(X.median(numeric_only=True)); oh = np.c_[num.values, np.eye(6)[X["city"].cat.codes.clip(0, 5)], np.eye(5)[X["payment"].cat.codes.clip(0, 4)], np.eye(4)[X["category"].cat.codes]]; m, s = oh[old].mean(0), oh[old].std(0) + 1e-9
    report("logistic regression", y[~old], LogisticRegression(max_iter=2000).fit((oh[old] - m) / s, y[old]).predict_proba((oh[~old] - m) / s)[:, 1])
    g = boost(X[old], y[old]); report("boosted trees (LightGBM)", y[~old], g.predict_proba(X[~old])[:, 1])
    idx = np.random.default_rng(0).random(len(y)) < .67; report("boosted trees, random split", y[~idx], boost(X[idx], y[idx]).predict_proba(X[~idx])[:, 1])
    L = X.assign(refund_issued=raw["refund_issued"].values); report("boosted trees + refund_issued", y[~old], boost(L[old], y[old]).predict_proba(L[~old])[:, 1])
