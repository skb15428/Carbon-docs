# Purpose: “How did Pune do last month?” can mean many things. Asking back every time is annoying, never asking is dangerous. The trick: work out all the readings and only ask if the answer would come out differently.
import itertools
from bi import warehouse
DIM = {"number": {"revenue": "sum(net)", "orders": "count(*)"}, "period": {"November": "day like '2026-11%'", "last 30 days": "day between '2026-11-18' and '2026-12-17'"}, "Pune": {"customers from Pune": "city = 'Pune'", "delivered to Pune": "ship_city = 'Pune'"}, "status": {"paid": "status = 'paid'", "all": "1=1"}}
def readings(db, dims, base, **fixed):          # every combination → growth against the period before
    out = {}
    for c in itertools.product(*(DIM[d] if d not in fixed else [fixed[d]] for d in dims)):
        s = dict(zip(dims, c)); f = lambda per: db.execute(f"select {DIM['number'][s['number']]} from orders where {per} and {DIM['Pune'][s['Pune']]} and {DIM['status'][s['status']]}").fetchone()[0]; now = f(DIM["period"][s["period"]]); old = f(base[s["period"]]); out[c] = now / old - 1
    return out
def spread(R, dims):          # which question makes the biggest difference?
    W = {}
    for i, d in enumerate(dims):
        G = {}
        for c, v in R.items(): G.setdefault(c[:i] + c[i + 1:], []).append(v)
        W[d] = max(max(g) - min(g) for g in G.values())
    return W
if __name__ == "__main__":
    db = warehouse(); dims = ["number", "period", "Pune", "status"]; base = {"November": "day like '2026-10%'", "last 30 days": "day between '2026-10-19' and '2026-11-17'"}; R = readings(db, dims, base); print(f"“How did Pune do last month?”: {len(R)} readings, growth between {min(R.values()):+.1%} and {max(R.values()):+.1%}\n\nwhat hangs on it:"); W = spread(R, dims); [print(f"   {d:8} up to {v * 100:4.1f} points → {'ASK' if v > .03 else 'don’t ask, state it with the answer'}") for d, v in sorted(W.items(), key=lambda x: -x[1])]
    R2 = readings(db, dims, base, number="revenue", period="November"); print(f"\nafter “revenue, in November”: {len(R2)} readings left, between {min(R2.values()):+.1%} and {max(R2.values()):+.1%}")
