# Purpose: step 1: messy columns. 24,000 orders as an export really looks. Every column is cleaned by one function that will later also run in the API; and one column is found that gives the answer away.
import re, numpy as np, pandas as pd
from orders import CITIES, PAY, make
CITY = {v.strip().lower(): k for k, vs in CITIES.items() for v in vs}; PAYS = {v.lower(): k for k, vs in PAY.items() for v in vs}
def clean(df):          # the one and only cleaning: training and API both call it
    out = pd.DataFrame(index=df.index)
    out["price"] = pd.to_numeric(df["price"].astype(str).str.replace(r"[₹,]|Rs\.?\s*", "", regex=True).replace("", np.nan), errors="coerce")
    d0, d1 = (pd.to_datetime(df[c].replace("NA", np.nan), format="mixed", dayfirst=True, errors="coerce") for c in ("ordered", "delivered")); out["days_to_deliver"] = (d1 - d0).dt.days; out["month"] = d0.dt.month
    out["city"] = df["city"].astype(str).str.strip().str.lower().map(CITY).fillna("other").astype("category"); out["payment"] = df["payment"].astype(str).str.lower().map(PAYS).fillna("other").astype("category"); out["category"] = df["category"].astype("category")
    d = df["discount"].astype(str).str.rstrip("%").replace("", "0").astype(float); out["discount"] = np.where(d > 1, d / 100, d)
    p = df["past_returns"].astype(float); out["past_returns"] = p.where((p >= 0) & (p < 100)); out["past_unknown"] = out["past_returns"].isna().astype(int); out["first_order"] = (df["first_order"] == "yes").astype(int)
    return out
if __name__ == "__main__":
    raw = make(); print(f"{len(raw):,} rows, of them exact copies: {raw.duplicated().sum()}\n"); print(raw.head(4).to_string(index=False)[:900])
    print("\nspellings: city", raw["city"].nunique(), "| payment", raw["payment"].nunique(), "| price formats e.g.", ", ".join(raw["price"].drop_duplicates().head(4)))
    raw = raw.drop_duplicates(); X = clean(raw); print(f"\nafter cleaning: city {X['city'].nunique()} values, payment {X['payment'].nunique()}; missing: price {X['price'].isna().mean():.1%}, delivery {X['days_to_deliver'].isna().mean():.1%}, past returns {X['past_unknown'].mean():.1%}")
    from sklearn.metrics import roc_auc_score
    y = raw["returned"]; print("\none column at a time, how well does it alone predict a return (AUC)?"); [print(f"   {c:16} {roc_auc_score(y, s):.2f}" + ("   ← too good: it's only known AFTER the return" if roc_auc_score(y, s) > .9 else "")) for c, s in (("refund_issued", raw["refund_issued"]), ("past_returns", X["past_returns"].fillna(0)), ("days_to_deliver", X["days_to_deliver"].fillna(3)), ("price", X["price"].fillna(X["price"].median())), ("order_id", raw["order_id"]))]
