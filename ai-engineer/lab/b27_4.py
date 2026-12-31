# Purpose: removing duplicates and leakage before training: rows imported twice, people with two accounts, and three ways the future gets into features (returns joined by order date, refunds from all time, orders counted past the cut-off). A small model is trained each way; the leaky versions look far better and are worthless.
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.metrics import roc_auc_score
from kaveri_db import make
items, cust = pd.read_parquet("/tmp/b27/items_clean.parquet"), pd.read_parquet("/tmp/b27/customers_clean.parquet")
past, label = pd.read_parquet("/tmp/b27/past.parquet"), pd.read_parquet("/tmp/b27/label.parquet")
con = make()
allret = pd.read_sql_query("SELECT o.customer_id, o.order_date, r.return_date, r.refund_amount FROM returns r JOIN (SELECT DISTINCT id, customer_id, order_date FROM orders) o ON o.id = r.order_id", con)
allord = pd.read_sql_query("SELECT DISTINCT id, customer_id, order_date FROM orders", con)
for t in (past, label): t["cut"] = pd.to_datetime(t.cut)                                   # the same type everywhere, or == quietly matches nothing
allret["order_date"], allord["order_date"] = pd.to_datetime(allret.order_date), pd.to_datetime(allord.order_date)

n = len(items); spend0 = items.spend.sum(); items = items.drop_duplicates()
print(f"rows imported twice: {n - len(items):,} of {n:,} item rows; spend was overstated by {spend0 / items.spend.sum() - 1:.1%}")
key = cust.email.str.lower(); person = cust.groupby(key).id.transform("min")                # one id per person: the first account
two = int((cust.id != person).sum()); to_person = dict(zip(cust.id, person))
print(f"people with two accounts (same email, different capitals): {two}; their rows now count as one customer")
items = items.assign(customer_id=items.customer_id.map(to_person))
for t in (past, label, allret, allord): t["customer_id"] = t.customer_id.map(to_person)
signup = cust.assign(customer_id=person).groupby("customer_id").signup_date.min()

def features(cut, leak=None):
    c = pd.Timestamp(cut); it = items[items.cut == cut]
    g = it.groupby("customer_id")
    f = pd.DataFrame({"orders": g.order_id.nunique(), "items": g.size(), "spend": g.spend.sum(), "avg_price": g.unit_price.mean(),
                      "days_since_last": (c - g.order_date.max()).dt.days, "share_app": g.channel.apply(lambda s: (s == "app").mean()),
                      "share_furniture": g.category.apply(lambda s: (s == "furniture").mean()), "share_textiles": g.category.apply(lambda s: (s == "textiles").mean())})
    f["days_as_customer"] = (c - signup.reindex(f.index)).dt.days
    p = past[past.cut == cut].groupby("customer_id").size(); f["past_returns"] = p.reindex(f.index).fillna(0); f["past_return_rate"] = f.past_returns / f["items"]
    if leak == "returns joined by order date":                                              # every return of an order placed before the cut, whenever it was made
        r = allret[allret.order_date < cut].groupby("customer_id").size(); f["past_returns"] = r.reindex(f.index).fillna(0); f["past_return_rate"] = f.past_returns / f["items"]
    if leak == "refunds from all time": f["refunds_total"] = allret.groupby("customer_id").refund_amount.sum().reindex(f.index).fillna(0)
    if leak == "orders counted past the cut-off": f["orders"] = allord.groupby("customer_id").size().reindex(f.index).fillna(0)
    y = label[label.cut == cut].groupby("customer_id").returns_next.sum().reindex(f.index).fillna(0) > 0
    return f.assign(cut=cut, person=f.index, y=y.astype(int)).reset_index(drop=True)
CUTS = sorted(items.cut.unique())
def run(leak=None, split="time"):
    d = pd.concat([features(c, leak) for c in CUTS], ignore_index=True); X = d.drop(columns=["cut", "person", "y"])
    if split == "time": tr, te = d.cut < CUTS[-1], d.cut == CUTS[-1]                     # train on the past, test on the latest cut-off
    else: r = np.random.default_rng(0).random(len(d)); tr, te = r < .75, r >= .75
    m = lgb.LGBMClassifier(n_estimators=200, learning_rate=.05, num_leaves=15, min_child_samples=20, verbose=-1).fit(X[tr], d.y[tr])
    auc = roc_auc_score(d.y[te], m.predict_proba(X[te])[:, 1]); top = X.columns[np.argmax(m.booster_.feature_importance("gain"))]
    return auc, top, d, tr, te
auc, top, d, tr, te = run()
print(f"\n{len(d):,} rows (customer × cut-off), {d.y.mean():.0%} return something in the next 90 days; test = the last cut-off, {te.sum():,} rows")
print(f"\n{'features':36} {'test AUC':>8}   most useful feature")
print(f"{'honest: only what was known':36} {auc:8.3f}   {top}")
for leak in ("returns joined by order date", "orders counted past the cut-off", "refunds from all time"):
    a, t, *_ = run(leak); print(f"{'leak: ' + leak:36} {a:8.3f}   {t}")
a, t, d2, tr2, te2 = run(split="random")
both = len(set(d2.person[tr2]) & set(d2.person[te2]))
print(f"{'honest, but a random split':36} {a:8.3f}   {t}  ({both:,} customers on both sides)")
