# Purpose: exercise solution: two window-function questions answered in SQL and again in pandas, and the answers compared: the top 2 products of each category by revenue with their share of the category (ties share a rank), and for each customer the days between their first and second order.
import pandas as pd
from kaveri_db import make
con = make(); con.execute("CREATE TEMP TABLE o AS SELECT DISTINCT * FROM orders WHERE status = 'delivered'")
top_sql = pd.read_sql_query("""
    WITH rev AS (SELECT p.category, p.id AS product_id, SUM(i.qty * i.unit_price) AS revenue
                 FROM o JOIN order_items i ON i.order_id = o.id JOIN products p ON p.id = i.product_id WHERE i.qty BETWEEN 1 AND 50 GROUP BY p.id)
    SELECT category, product_id, revenue, ROUND(100.0 * revenue / SUM(revenue) OVER (PARTITION BY category), 1) AS share,
           DENSE_RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rk
    FROM rev ORDER BY category, rk""", con).query("rk <= 2").reset_index(drop=True)          # rank in the inner query, filter outside it
gap_sql = pd.read_sql_query("""
    SELECT customer_id, julianday(d2) - julianday(d1) AS days FROM (
      SELECT customer_id, order_date AS d2, LAG(order_date) OVER w AS d1, ROW_NUMBER() OVER w AS n FROM o WINDOW w AS (PARTITION BY customer_id ORDER BY order_date))
    WHERE n = 2 ORDER BY customer_id""", con)

o = pd.read_sql_query("SELECT * FROM o", con); it = pd.read_sql_query("SELECT * FROM order_items", con); pr = pd.read_sql_query("SELECT * FROM products", con)
x = it[it.qty.between(1, 50) & it.order_id.isin(o.id)].merge(pr, left_on="product_id", right_on="id")
rev = x.assign(revenue=x.qty * x.unit_price).groupby(["category", "product_id"], as_index=False).revenue.sum()
rev["share"] = (100 * rev.revenue / rev.groupby("category").revenue.transform("sum")).round(1)
rev["rk"] = rev.groupby("category").revenue.rank(method="dense", ascending=False).astype(int)
top_pd = rev[rev.rk <= 2].sort_values(["category", "rk"]).reset_index(drop=True)
o["order_date"] = pd.to_datetime(o.order_date); o = o.sort_values(["customer_id", "order_date"])
o["n"] = o.groupby("customer_id").cumcount() + 1; o["gap"] = o.groupby("customer_id").order_date.diff().dt.total_seconds() / 86400
gap_pd = o[o.n == 2][["customer_id", "gap"]].rename(columns={"gap": "days"}).reset_index(drop=True)

print(top_sql.head(4).to_string(index=False))
same_top = top_sql[["category", "product_id", "rk"]].equals(top_pd[["category", "product_id", "rk"]]) and (top_sql.share - top_pd.share).abs().max() < 0.05
same_gap = gap_sql.customer_id.equals(gap_pd.customer_id) and abs(gap_sql.days - gap_pd.days).max() < 1e-4   # compare unrounded: rounding each side can differ by 0.01
print(f"\ntop 2 per category: {len(top_sql)} rows, SQL and pandas agree: {same_top}")
print(f"first to second order: {len(gap_sql):,} customers, median {gap_sql.days.median():.0f} days, SQL and pandas agree: {same_gap}")
assert same_top and same_gap
print("everything right")
