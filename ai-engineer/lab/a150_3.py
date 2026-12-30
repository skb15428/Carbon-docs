# Purpose: the most expensive join in machine learning. For every order in March we want to know what the customer was like THEN. If you simply join today's values, the answer's already in the question. Three joins, the same model: what does the exam promise, what comes out live?
import numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
def world(n=6000, days=180, seed=0):          # each customer: number of complaints so far, day by day; whoever sends something back complains AFTERWARDS
    r = np.random.default_rng(seed); O, F = [], [(c, 0, 0) for c in range(n)]
    for c in range(n):
        nerve, seen = r.gamma(.8, .35), 0
        for t in np.sort(r.choice(np.arange(5, days), r.integers(1, 5), replace=False)):
            back = r.random() < min(.9, .06 + .5 * nerve); O.append((c, int(t), int(back)))
            if back or r.random() < nerve * .2: seen += 1; F.append((c, int(t) + int(r.integers(1, 6)), seen))
    return pd.DataFrame(O, columns=["customer", "day", "back"]).sort_values("day").reset_index(drop=True), pd.DataFrame(F, columns=["customer", "known", "complaints"]).sort_values("known")
def then(O, F, late=0): G = F.assign(known=F.known + late); return pd.merge_asof(O, G, left_on="day", right_on="known", by="customer", allow_exact_matches=False).complaints.fillna(0)          # the last value that was known BEFORE the order
if __name__ == "__main__":
    O, F = world(); now = F.groupby("customer").complaints.last(); X = {"today's value (wrong)": O.customer.map(now).to_numpy(), "value on the day of the order": then(O, F).to_numpy()}; live = then(O, F).to_numpy(); tr = (O.day < 120).to_numpy(); y = O.back.to_numpy(); print("joined how                     | the exam promises | live it's")
    for n, x in X.items(): m = GradientBoostingClassifier(n_estimators=30, random_state=0).fit(x[tr, None], y[tr]); print(f"{n:30} | {roc_auc_score(y[~tr], m.predict_proba(x[~tr, None])[:, 1]):17.2f} | {roc_auc_score(y[~tr], m.predict_proba(live[~tr, None])[:, 1]):.2f}")
    e = O[O.back == 1].iloc[-5]; h = F[F.customer == e.customer]; print(f"\nan example: customer {e.customer}, order on day {e.day}, sent back. complaints known: " + ", ".join(f"from day {k}: {v}" for _, k, v in h.itertuples(index=False)) + f"\n   today's value: {now[e.customer]}, on day {e.day} it was: {int(then(O, F)[e.name])}. The complaint came BECAUSE he sent it back")
