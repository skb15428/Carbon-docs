# Purpose: pulling a dataset for “will this customer return something in the next 90 days?”: one parameterised query per cut-off date, so features only see what was known on that day and the label only what came after. Shows what an index does to the query plan and the time, what string-built SQL lets through, and how many future returns a careless join would let into the features.
import os, sqlite3, time
import pandas as pd
from kaveri_db import make
con = make(); os.makedirs("/tmp/b27", exist_ok=True)
CUTS = ["2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]; HORIZON = 90

ITEMS = """SELECT :cut AS cut, o.id AS order_id, o.customer_id, o.order_date, o.status, o.channel, i.product_id, p.category, i.qty, i.unit_price
           FROM orders o JOIN order_items i ON i.order_id = o.id JOIN products p ON p.id = i.product_id
           WHERE o.order_date < :cut"""                                         # only orders placed before the cut-off
PAST = """SELECT :cut AS cut, o.customer_id, r.order_id, r.return_date, r.refund_amount FROM returns r JOIN (SELECT DISTINCT id, customer_id FROM orders) o ON o.id = r.order_id
          WHERE r.return_date <= :cut"""                                         # returns already made by the cut-off
LABEL = """SELECT :cut AS cut, o.customer_id, COUNT(*) AS returns_next FROM returns r JOIN (SELECT DISTINCT id, customer_id FROM orders) o ON o.id = r.order_id
           WHERE r.return_date > :cut AND r.return_date <= date(:cut, '+' || :h || ' days') GROUP BY o.customer_id"""

lookup = "SELECT COUNT(*) FROM orders WHERE customer_id = ? AND order_date < ?"
for label in ("no index", "index on (customer_id, order_date)"):
    if label != "no index": con.execute("CREATE INDEX ix_orders ON orders (customer_id, order_date)")
    plan = con.execute("EXPLAIN QUERY PLAN " + lookup, (7, CUTS[2])).fetchall()[0][-1]
    t0 = time.perf_counter()
    for c in range(1, 2001): con.execute(lookup, (c, CUTS[2])).fetchone()
    print(f"{label:34}: plan “{plan}”, 2,000 customers looked up in {(time.perf_counter() - t0) * 1e3:.0f} ms")

name = "x' OR '1'='1"
built = con.execute(f"SELECT COUNT(*) FROM customers WHERE name = '{name}'").fetchone()[0]
param = con.execute("SELECT COUNT(*) FROM customers WHERE name = ?", (name,)).fetchone()[0]
print(f"\na name typed as {name!r}: SQL built with an f-string matches {built:,} customers, with a ? parameter {param}")

leak = con.execute("""SELECT COUNT(*), SUM(r.refund_amount) FROM returns r JOIN (SELECT DISTINCT id, order_date FROM orders) o ON o.id = r.order_id
                      WHERE o.order_date < :cut AND r.return_date > :cut""", {"cut": CUTS[2]}).fetchone()
print(f"returns of orders placed before {CUTS[2]} but made after it: {leak[0]} (₹{leak[1]:,.0f}); joined on the order date alone they would sit in the features")

frames = {"items": [], "past": [], "label": []}; t0 = time.perf_counter()
print(f"\n{'cut-off':11} {'item rows':>9} {'past returns':>12} {'customers with a return in the next 90 days':>44}")
for cut in CUTS:
    for k, sql in (("items", ITEMS), ("past", PAST), ("label", LABEL)): frames[k].append(pd.read_sql_query(sql, con, params={"cut": cut, "h": HORIZON}))
    print(f"{cut:11} {len(frames['items'][-1]):9,} {len(frames['past'][-1]):12,} {len(frames['label'][-1]):44,}")
for k, v in frames.items(): pd.concat(v).to_parquet(f"/tmp/b27/{k}.parquet")
pd.read_sql_query("SELECT * FROM customers", con).to_parquet("/tmp/b27/customers.parquet")
size = sum(os.path.getsize(f"/tmp/b27/{f}") for f in os.listdir("/tmp/b27"))
print(f"pulled in {(time.perf_counter() - t0) * 1e3:.0f} ms; 4 files, {size / 1024:.0f} KB, the customers table as it is (cleaning comes next)")
