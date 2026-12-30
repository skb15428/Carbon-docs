# Purpose: two quite different kinds of change. An advertisement brings other customers (the INPUTS change). Or the same customers suddenly behave differently (the RULES change). What does the model notice, what do you see from outside, and does retraining help?
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from churn import NAMES, people
def psi(a, b, k=10): q = np.quantile(a, np.linspace(0, 1, k + 1)[1:-1]); f = lambda x: np.bincount(np.searchsorted(q, x), minlength=k) / len(x) + 1e-4; A, B = f(a), f(b); return float(((B - A) * np.log(B / A)).sum())
fit = lambda X, y: GradientBoostingClassifier(n_estimators=60, max_depth=3, random_state=0).fit(X, y)
if __name__ == "__main__":
    X, y = people(8000, 1); m = fit(X, y); print("month              | right with the old model | retrained | largest PSI of an input | PSI of the answers")
    for n, k in (("as always", {}), ("an ad: other people", dict(ads=1.)), ("a rival: other rules", dict(rules=1.)), ("both", dict(ads=1., rules=1.))):
        A, b = people(8000, 2, **k); T, t = people(8000, 3, **k); P = [psi(X[:, i], T[:, i]) for i in range(6)]; print(f"{n:20}| {m.score(T, t):23.1%} | {fit(A, b).score(T, t):9.1%} | {max(P):6.2f}  ({NAMES[int(np.argmax(P))]:10})   | {psi(m.predict_proba(X)[:, 1], m.predict_proba(T)[:, 1]):.2f}")
    print("\nPSI over 0.2 counts as “look at it”. The ad is loud, but retraining brings nothing: the new people are harder to judge. The rival is silent (no input looks different), costs 15 points, and retraining brings them all back")
