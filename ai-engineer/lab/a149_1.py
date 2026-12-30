# Purpose: “train it again, exactly as in June”. A model needs five things to come out the same: code, data, settings, the seed, the versions of the libraries. We leave out one at a time and see what comes back.
import hashlib, numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from churn import people
XT, yT = people(20_000, 99)
def fit(seed=7, depth=3, data=6000, cut=False, trees=80):
    X, y = people(data, 1); f = (lambda Z: np.minimum(Z, 40)) if cut else (lambda Z: Z); m = GradientBoostingClassifier(n_estimators=trees, max_depth=depth, subsample=.6, random_state=seed).fit(f(X), y); return m.predict_proba(f(XT))[:, 1]
June = fit()
CASES = {"all five noted": dict(), "seed forgotten": dict(seed=1), "settings: “depth 3 or 4?”": dict(depth=4), "data: 600 rows more by now": dict(data=6600), "code: values cut off at 40": dict(cut=True)}
if __name__ == "__main__":
    print("June: right in", f"{((June > .5) == yT).mean():.2%}", "of 20,000 customers\n"); print("what's missing              | right  | customers judged differently | the same model?")
    for n, k in CASES.items(): p = fit(**k); print(f"{n:27} | {((p > .5) == yT).mean():.2%} | {((p > .5) != (June > .5)).sum():28,} | {'yes, number for number' if np.array_equal(p, June) else 'no'}")
    print("\nin most of the cases the score hardly changes, so nobody notices. But the customer who asks “why was I refused in June?” gets another answer")
    print("a fingerprint of the data takes a line:", hashlib.sha256(people(6000, 1)[0].tobytes()).hexdigest()[:12], "against", hashlib.sha256(people(6600, 1)[0].tobytes()).hexdigest()[:12])
