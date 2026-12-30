# Purpose: “₹1.23 crore” alone nobody can check. We turn the query back into words, from its tree and not by a model (that would describe what it had wanted to do), and hang on what one needs for trusting it: source, age, how many rows, compared with what.
import sqlglot
from sqlglot import exp
from bi import warehouse
WORD = {"orders": "orders", "net": "price without tax", "day": "day", "city": "customer's city", "status": "status", "channel": "channel", "amount": "refund", "returns": "returns", "id": "number"}; OP = {exp.EQ: "is", exp.NEQ: "isn't", exp.GTE: "from", exp.LTE: "up to", exp.GT: "over", exp.LT: "under"}
def words(q):          # the query as sentences
    t = sqlglot.parse_one(q, read="sqlite"); w = lambda c: WORD.get(c.name, c.name); L = []
    for e in t.expressions:
        a = e.find(exp.Sum, exp.Count, exp.Avg)
        if a: d = a.find(exp.Distinct); L.append({"Sum": "sum of", "Count": "number of", "Avg": "average of"}[type(a).__name__] + (" different " if d else " ") + (w(a.find(exp.Column)) if a.find(exp.Column) else "rows"))
    conds = [f"{w(c.this)} {OP[type(c)]} {c.expression.name}" for c in t.find_all(*OP) if isinstance(c.this, exp.Column) and isinstance(c.expression, exp.Literal)]; b = t.find(exp.Between); conds += [f"{w(b.this)} from {b.args['low'].name} to {b.args['high'].name}"] if b else []; g = t.args.get("group"); return f"{' and '.join(L)}, from: {', '.join(sorted({w(x) for x in t.find_all(exp.Table)}))}; only: {'; '.join(conds) or 'no restriction!'}" + (f"; per {', '.join(w(x) for x in g.expressions)}" if g else "")
def card(db, q, before, updated="2026-12-17 06:00"): v, n = db.execute(q).fetchone()[0], db.execute(f"select count(*) from ({q.replace(q[7:q.index(' from ')], 'id', 1)})").fetchone()[0]; b = db.execute(before).fetchone()[0]; return f"₹{v:,.0f}\n   counted:  {words(q)}\n   based on: {n:,} rows, table orders, as of {updated}\n   compared: {v / b - 1:+.1%} with the month before (₹{b:,.0f})"
if __name__ == "__main__":
    db = warehouse(); q = lambda a, b: f"select sum(net) from orders where day between '{a}' and '{b}' and status = 'paid' and city = 'Pune'"; print("question: sales in Pune in November?\n\n" + card(db, q("2026-11-01", "2026-11-30"), q("2026-10-01", "2026-10-31")))
    print("\nand when the model has made a mistake, one can see it:"); [print("  ", words(x)) for x in ("select sum(net) from orders where day between '2025-11-01' and '2025-11-30' and city = 'Pune'", "select count(distinct customer_id) from orders where status = 'open'", "select avg(net) from orders")]
