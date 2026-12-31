# Purpose: explaining each choice with numbers: every cleaning step is written down with its reason, and then switched off one at a time to see what it protects: the rows it touches, the revenue a report would show, the share of customers labelled, and the test AUC. Prints the decision log an interviewer (or a reviewer) would want to read.
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.metrics import roc_auc_score
RAW = {k: pd.read_parquet(f"/tmp/b27/{k}.parquet") for k in ("customers", "items", "past", "label")}
STEPS = []
def step(why):
    def add(fn): STEPS.append((fn.__name__.replace("_", " "), why, fn)); return fn
    return add
@step("staff test accounts are not customers")
def drop_test_accounts(t): keep = ~t["customers"].email.str.endswith(".test"); t["customers"] = t["customers"][keep]; t["items"] = t["items"][t["items"].customer_id.isin(t["customers"].id)]
@step("0 and 999 are typos at the till; 999 sofas would swamp the spend")
def drop_impossible_quantities(t): t["items"] = t["items"][t["items"].qty.between(1, 50)]
@step("nothing was bought or delivered")
def leave_out_cancelled(t): t["items"] = t["items"][t["items"].status != "cancelled"]
@step("part of one day’s import ran twice")
def drop_rows_imported_twice(t): t["items"] = t["items"].drop_duplicates()
@step("two accounts split one person’s history")
def one_id_per_person(t):
    c = t["customers"]; m = dict(zip(c.id, c.groupby(c.email.str.lower()).id.transform("min")))
    for k in ("items", "past", "label"): t[k] = t[k].assign(customer_id=t[k].customer_id.map(m).fillna(t[k].customer_id))
@step("04/03/2025 means 4 March here; a guess reads it as 3 April")
def parse_dates_explicitly(t):
    s = t["customers"].signup_date; d = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    for f in ("%d/%m/%Y", "%d %b %Y"): d = d.fillna(pd.to_datetime(s, format=f, errors="coerce"))
    t["customers"] = t["customers"].assign(signup_date=d)
def build(skip=None):
    t = {k: v.copy() for k, v in RAW.items()}
    for name, _, fn in STEPS:
        if name != skip: fn(t)
    c = t["customers"]
    if not pd.api.types.is_datetime64_any_dtype(c.signup_date): c = c.assign(signup_date=pd.to_datetime(c.signup_date, format="mixed", errors="coerce"))
    it = t["items"].assign(order_date=lambda x: pd.to_datetime(x.order_date), spend=lambda x: x.qty * x.unit_price)
    signup = c.assign(p=c.id).set_index("id").signup_date
    rows = []
    for cut in sorted(it.cut.unique()):
        k = pd.Timestamp(cut); g = it[it.cut == cut].groupby("customer_id")
        f = pd.DataFrame({"orders": g.order_id.nunique(), "items": g.size(), "spend": g.spend.sum(), "avg_price": g.unit_price.mean(), "days_since_last": (k - g.order_date.max()).dt.days,
                          "share_app": g.channel.apply(lambda s: (s == "app").mean()), "share_furniture": g.category.apply(lambda s: (s == "furniture").mean())})
        f["days_as_customer"] = (k - signup.groupby(level=0).min().reindex(f.index)).dt.days
        f["past_return_rate"] = t["past"][t["past"].cut == cut].groupby("customer_id").size().reindex(f.index).fillna(0) / f["items"]
        f["y"] = (t["label"][t["label"].cut == cut].groupby("customer_id").returns_next.sum().reindex(f.index).fillna(0) > 0).astype(int)
        rows.append(f.assign(cut=cut))
    d = pd.concat(rows); last = d.cut == d.cut.max(); X = d.drop(columns=["y", "cut"])
    m = lgb.LGBMClassifier(n_estimators=200, learning_rate=.05, num_leaves=15, min_child_samples=20, verbose=-1).fit(X[~last], d.y[~last])
    auc = roc_auc_score(d.y[last], m.predict_proba(X[last])[:, 1])
    return {"item rows": len(it), "customers": int(last.sum()), "revenue": it[it.cut == it.cut.max()].spend.sum(), "labelled": d.y[last].mean(), "auc": auc}
base = build()
print(f"all steps on: {base['customers']:,} customers at the last cut-off, revenue so far ₹{base['revenue'] / 1e7:.2f} crore, {base['labelled']:.1%} labelled, test AUC {base['auc']:.3f}\n")
print(f"{'switch off one step':28} {'item rows':>9} {'customers':>9} {'revenue':>14} {'labelled':>8} {'AUC':>6}   why the step is there")
for name, why, _ in STEPS:
    r = build(skip=name)
    print(f"{name:28} {r['item rows'] - base['item rows']:+9,} {r['customers'] - base['customers']:+9,} {r['revenue'] / base['revenue'] - 1:+14.1%} {r['labelled'] - base['labelled']:+8.1%} {r['auc'] - base['auc']:+6.3f}   {why}")
