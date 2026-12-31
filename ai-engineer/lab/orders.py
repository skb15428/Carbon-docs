# orders.py: orders of the shop Kaveri Home and whether they were sent back, written the way real exports look: prices as text, cities spelled five ways, three date formats, missing values as "NA", 999 or blank, duplicated rows, and one column that gives the answer away. Used by build B18. month 7 can be shifted.
import datetime as dt, numpy as np, pandas as pd
CATS = ["kitchen appliance", "cookware", "home decor", "bedding"]; CITIES = {"Pune": ["Pune", "pune", " PUNE ", "Poona"], "Mumbai": ["Mumbai", "mumbai", "Bombay"], "Bengaluru": ["Bengaluru", "Bangalore", "bangalore"], "Delhi": ["Delhi", "New Delhi", "delhi "], "Nashik": ["Nashik", "Nasik"], "Nagpur": ["Nagpur"]}
PAY = {"UPI": ["UPI", "upi"], "card": ["Card", "card", "CARD"], "cod": ["COD", "cash on delivery", "Cash on Delivery"], "wallet": ["Wallet"], "emi": ["EMI"]}
def make(n=24_000, seed=0, months=(1, 2, 3, 4, 5, 6), shift=False):
    r = np.random.default_rng(seed); m = r.choice(months, n); day = r.integers(1, 28, n); cat = r.choice(4, n, p=[.35, .3, .2, .15]); price = np.round(np.exp(r.normal(np.array([7.8, 7.0, 7.2, 7.4])[cat], .5)), -1) * (1.2 if shift else 1)
    city = r.choice(list(CITIES), n, p=[.3, .25, .2, .12, .08, .05] if not shift else [.18, .2, .15, .1, .07, .30]); pay = r.choice(list(PAY), n, p=[.45, .25, .2, .08, .02] if not shift else [.35, .2, .2, .05, .2])
    late = r.poisson(np.where(np.isin(city, ["Nashik", "Nagpur"]), 4.5, 2.5)); past = np.where(r.random(n) < .2, -1, r.poisson(.6, n)); disc = r.choice([0, .05, .1, .2, .3], n, p=[.4, .2, .2, .15, .05]); first = r.random(n) < .25
    z = -2.6 + .9 * (cat == 0) + .35 * (cat == 3) + .5 * (np.log(price) - 7.3) + .22 * (late - 3) + .55 * np.clip(past, 0, 5) + .8 * (pay == "cod") + .9 * disc + .3 * first + (.6 * (pay == "emi") if shift else 0)
    back = r.random(n) < 1 / (1 + np.exp(-z)); refund = back & (r.random(n) < .95)
    d0 = [dt.date(2026, int(a), int(b)) for a, b in zip(m, day)]; d1 = [a + dt.timedelta(days=int(l) + 1) for a, l in zip(d0, late)]
    fmt = lambda d, k: d.isoformat() if k == 0 else d.strftime("%d/%m/%Y") if k == 1 else d.strftime("%-d %b %Y")
    f = r.integers(0, 3, n); pr = [("" if r.random() < .03 else [f"₹{int(p):,}", f"{int(p)}", f"{p:.2f}", f"Rs. {int(p)}"][r.integers(0, 4)]) for p in price]
    df = pd.DataFrame({"order_id": 100_000 + np.argsort(np.argsort([a.toordinal() * 100 + i % 100 for i, a in enumerate(d0)])), "ordered": [fmt(a, k) for a, k in zip(d0, f)], "delivered": [("NA" if r.random() < .02 else fmt(b, k)) for b, k in zip(d1, f)],
        "category": [CATS[c] for c in cat], "price": pr, "city": [r.choice(CITIES[c]) for c in city], "payment": [r.choice(PAY[p]) for p in pay], "discount": [("" if d == 0 and r.random() < .5 else f"{int(d * 100)}%" if r.random() < .5 else f"{d}") for d in disc],
        "past_returns": np.where(r.random(n) < .03, 999, past), "first_order": np.where(first, "yes", "no"), "refund_issued": refund.astype(int), "returned": back.astype(int)})
    dup = df.sample(frac=.02, random_state=seed); return pd.concat([df, dup]).sample(frac=1, random_state=seed + 1).reset_index(drop=True)
