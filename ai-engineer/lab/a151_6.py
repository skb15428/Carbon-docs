# Purpose: solution to the exercise: a watcher that compares every input with the reference, needs enough customers, and only reports what's been over the limit twice in a row.
import numpy as np
class Watch:
    def __init__(s, X, names, limit=.2, least=1000, k=10): s.q = [np.quantile(X[:, i], np.linspace(0, 1, k + 1)[1:-1]) for i in range(X.shape[1])]; s.ref = [s.share(X[:, i], i, k) for i in range(X.shape[1])]; s.names, s.limit, s.least, s.k, s.run = names, limit, least, k, {}
    def share(s, x, i, k): return np.bincount(np.searchsorted(s.q[i], x), minlength=k) / len(x) + 1e-4
    def look(s, X):
        if len(X) < s.least: return "too few customers, no verdict"
        out = []
        for i, n in enumerate(s.names): b = s.share(X[:, i], i, s.k); p = float(((b - s.ref[i]) * np.log(b / s.ref[i])).sum()); s.run[n] = s.run.get(n, 0) + 1 if p > s.limit else 0; out += [(n, round(p, 2))] if s.run[n] >= 2 else []
        return out
if __name__ == "__main__":
    from churn import NAMES, people
    w = Watch(people(8000, 1)[0], NAMES); print("normal:       ", w.look(people(5000, 2)[0])); print("ad, 1st day:  ", w.look(people(5000, 3, ads=1)[0])); r = w.look(people(5000, 4, ads=1)[0]); print("ad, 2nd day:  ", r); print("50 customers: ", w.look(people(50, 5)[0])); assert "age_months" in dict(r) and w.look(people(5000, 6)[0]) == []
