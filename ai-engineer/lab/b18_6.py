# Purpose: step 6: explaining one prediction. For the order from the API (0.82), how much did each column push it up or down? The pieces add up exactly to the model's score. Then: what across all orders matters most, and what would change this one.
import numpy as np, pandas as pd, warnings
import lightgbm as lgb
from b18_1 import clean
from b18_2 import boost, data
warnings.filterwarnings("ignore")
if __name__ == "__main__":
    raw, X, y, old = data(); m = boost(X[old], y[old], seed=0)
    o = pd.DataFrame([{"ordered": "15/05/2026", "delivered": "21/05/2026", "category": "kitchen appliance", "price": "₹4,999", "city": "Bombay", "payment": "cash on delivery", "discount": "20%", "past_returns": 2, "first_order": "no"}]); x = clean(o).drop(columns="month")[X.columns]
    for c in x.columns:
        if str(X[c].dtype) == "category": x[c] = pd.Categorical(x[c], categories=X[c].cat.categories)
    c = m.booster_.predict(x, pred_contrib=True)[0]; base, parts = c[-1], dict(zip(X.columns, c[:-1])); p = 1 / (1 + np.exp(-(base + sum(parts.values()))))
    print(f"this order: probability {p:.2f} (the model says {m.predict_proba(x)[0, 1]:.2f}); average order: {1 / (1 + np.exp(-base)):.2f}\nwhat pushed it (in log-odds, they add up exactly):")
    for k, v in sorted(parts.items(), key=lambda kv: -abs(kv[1])): print(f"   {k:16} {str(x[k].iloc[0]):>18}  {v:+.2f}")
    allc = m.booster_.predict(X[~old], pred_contrib=True)[:, :-1]; imp = pd.Series(np.abs(allc).mean(0), X.columns).sort_values(ascending=False); print("\nacross May–Jun, average size of each column's push:", ", ".join(f"{k} {v:.2f}" for k, v in imp.head(5).items()))
    for what, change in (("paid by UPI instead", {"payment": "UPI"}), ("delivered in 2 days", {"delivered": "17/05/2026"}), ("no returns before", {"past_returns": 0}), ("all three", {"payment": "UPI", "delivered": "17/05/2026", "past_returns": 0})):
        z = clean(o.assign(**change)).drop(columns="month")[X.columns]
        for c in z.columns:
            if str(X[c].dtype) == "category": z[c] = pd.Categorical(z[c], categories=X[c].cat.categories)
        print(f"   if {what:22} → {m.predict_proba(z)[0, 1]:.2f}")
