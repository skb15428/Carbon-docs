# Purpose: “average order value of the last 30 days”, computed twice: by Asha in the notebook for training, by Ravi in the app. Both are sensible, both are a little different. What happens to the model that learnt from one and gets the other?
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
def world(n, seed):          # per customer up to 12 orders: age in days, amount, cancelled?; new customers have none
    r = np.random.default_rng(seed); k = r.poisson(4, n); O = [(np.sort(r.exponential(18, c)), r.gamma(2.5, 900, c), r.random(c) < .2) for c in k]; true = np.array([a[(d < 30) & ~c].mean() if ((d < 30) & ~c).any() else np.nan for d, a, c in O]); z = np.where(np.isnan(true), -1.2, (true - 2100) / 550); return O, (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
def notebook(O): return np.array([a[(d < 30) & ~c].mean() if ((d < 30) & ~c).any() else -1 for d, a, c in O])          # no order → −1, cancelled ones don't count
APP = {"exactly the same": notebook, "counts cancelled orders too": lambda O: np.array([a[d < 30].mean() if (d < 30).any() else -1 for d, a, c in O]), "since the 1st of the month (it’s the 12th)": lambda O: np.array([a[(d < 12) & ~c].mean() if ((d < 12) & ~c).any() else -1 for d, a, c in O]), "no order → 0 instead of −1": lambda O: np.where((v := notebook(O)) < 0, 0, v), "amount in paise": lambda O: np.where((v := notebook(O)) < 0, -1, v * 100)}
if __name__ == "__main__":
    O, y = world(20_000, 1); m = GradientBoostingClassifier(n_estimators=60, max_depth=3, random_state=0).fit(notebook(O)[:, None], y); OT, yT = world(20_000, 2); ref = notebook(OT); print("the app computes …                          | right | customers with another value"); base = m.score(ref[:, None], yT)
    for n, f in APP.items(): v = f(OT); print(f"{n:43} | {m.score(v[:, None], yT):.1%} | {(np.abs(v - ref) > .01).mean():.0%}")
    print("\nno error message anywhere, every number looks sensible. One definition in one place, used by both, is the whole idea of a feature store")
