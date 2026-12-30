# Purpose: whether a customer comes back you only know after 30 days. Until then the model is flying blind. Can its own probabilities say how good it probably is? Sometimes: with other people yes, with other rules no.
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import GradientBoostingClassifier
from churn import people
def guess(p): return np.maximum(p, 1 - p).mean()          # if it says 80%, it should be right in 80%: the average is the estimate
if __name__ == "__main__":
    X, y = people(12_000, 1); m = CalibratedClassifierCV(GradientBoostingClassifier(n_estimators=60, max_depth=3, random_state=0), cv=3).fit(X, y); print("                     | estimated at once, no labels | true, after 30 days | 300 labels after 3 days (± by chance)")
    for n, k in (("as always", {}), ("an ad: other people", dict(ads=1.)), ("a rival: other rules", dict(rules=1.))):
        T, t = people(20_000, 3, **k); p = m.predict_proba(T)[:, 1]; ok = (p > .5) == t; r = np.random.default_rng(0); S = [ok[r.choice(20_000, 300)].mean() for _ in range(300)]; print(f"{n:20} | {guess(p):28.1%} | {ok.mean():19.1%} | {np.mean(S):.1%} ± {np.std(S) * 2:.1%}")
    print("\nthe estimate believes in the old rules. So: a small quick sample of true answers (ring up 300 people), and signs that come early (has he opened the mail?)")
