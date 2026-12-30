# Purpose: how often do you retrain, and with how much of the past? 24 months in which behaviour slowly changes, with a jump in month 15. Five habits, each with its cost.
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from churn import people
def month(t, n=1500, seed=0): return people(n, 1000 * seed + t + 100, rules=min(1, max(0, t) * .015 + (.55 if t >= 15 else 0)))
fit = lambda M: GradientBoostingClassifier(n_estimators=40, max_depth=3, random_state=0).fit(np.concatenate([x for x, _ in M]), np.concatenate([y for _, y in M]))
def habit(when, window, seed=0):
    M = [month(t, seed=seed) for t in range(-5, 24)]; m = fit(M[:5]); R, k, base = [], 0, None
    for t in range(24):
        X, y = M[t + 5]; R.append(m.score(X, y)); base = R[0] if base is None else base
        if when(t, R, base): m = fit(M[max(0, t + 6 - window):t + 6]); k += 1
    return np.mean(R), np.mean(R[15:19]), k
if __name__ == "__main__":
    H = {"never": (lambda t, R, b: False, 5), "every 6 months, last 5": (lambda t, R, b: t % 6 == 5, 5), "every month, last 5": (lambda t, R, b: True, 5), "every month, everything": (lambda t, R, b: True, 99), "every month, last 1": (lambda t, R, b: True, 1), "only if 3 points worse, last 2": (lambda t, R, b: R[-1] < b - .03, 2)}
    print("habit                           | right, 24 months | the 4 months after the jump | trainings"); [print(f"{n:32}| {a:16.1%} | {b:27.1%} | {k:.0f}") for n, (w, z) in H.items() for a, b, k in [np.mean([habit(w, z, s) for s in range(4)], 0)]]
