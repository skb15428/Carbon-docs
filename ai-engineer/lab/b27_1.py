# Purpose: joins, grouping and window functions on an invented shop database, with the traps interviewers set: an inner join that drops customers, a join that counts split payments twice, NULLs that vanish from a filter, rows imported twice, and city names spelt five ways. Then window functions: ranks, running totals and the days between orders.
import sqlite3
from kaveri_db import make
con = make(); q = lambda sql, *a: con.execute(sql, a).fetchall()
one = lambda sql, *a: q(sql, *a)[0][0]

print("1. inner or left join: how many customers?")
print(f"   customers {one('SELECT COUNT(*) FROM customers')},  inner join with orders {one('SELECT COUNT(DISTINCT c.id) FROM customers c JOIN orders o ON o.customer_id = c.id')},"
      f"  left join {one('SELECT COUNT(DISTINCT c.id) FROM customers c LEFT JOIN orders o ON o.customer_id = c.id')}  (customers with no orders vanish from the inner join)")

print("\n2. rows imported twice")
print(f"   order rows {one('SELECT COUNT(*) FROM orders')}, distinct order ids {one('SELECT COUNT(DISTINCT id) FROM orders')}")
q("CREATE TEMP TABLE o AS SELECT DISTINCT * FROM orders")                     # one row per order from here on

print("\n3. revenue: join items and payments together, or add each up first")
items = one("SELECT SUM(i.qty * i.unit_price) FROM o JOIN order_items i ON i.order_id = o.id WHERE o.status = 'delivered' AND i.qty BETWEEN 1 AND 50")
fan = one("SELECT SUM(i.qty * i.unit_price) FROM o JOIN order_items i ON i.order_id = o.id JOIN payments p ON p.order_id = o.id WHERE o.status = 'delivered' AND i.qty BETWEEN 1 AND 50")
dup = one("SELECT SUM(i.qty * i.unit_price) FROM orders o JOIN order_items i ON i.order_id = o.id WHERE o.status = 'delivered' AND i.qty BETWEEN 1 AND 50")
print(f"   items only:                  ₹{items:,.0f}\n   items joined to payments:    ₹{fan:,.0f}  ({fan / items - 1:+.1%}: a split payment repeats every item of its order)")
print(f"   items joined to the raw orders table: ₹{dup:,.0f}  ({dup / items - 1:+.1%}: the rows imported twice)")

print("\n4. NULL: a filter that quietly drops rows")
n_all, n_app, n_not, n_null = (one(f"SELECT COUNT(*) FROM o {w}") for w in ("", "WHERE channel = 'app'", "WHERE channel != 'app'", "WHERE channel IS NULL"))
print(f"   orders {n_all}: channel = 'app' {n_app}, channel != 'app' {n_not}; the {n_null} orders with no channel are in neither (NULL != 'app' is not true)")
print(f"   COUNT(*) {n_all} vs COUNT(channel) {one('SELECT COUNT(channel) FROM o')}")

print("\n5. GROUP BY city, before and after cleaning the names")
raw = q("SELECT city, COUNT(*) FROM customers GROUP BY city ORDER BY 2 DESC")
print(f"   {len(raw)} groups as typed, e.g. " + ", ".join(f"{c!r} {n}" for c, n in raw if c.strip().lower() in ('bengaluru', 'bangalore', 'blr')))
clean = q("""SELECT CASE LOWER(TRIM(city)) WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bombay' THEN 'Mumbai' WHEN 'poona' THEN 'Pune'
                WHEN 'new delhi' THEN 'Delhi' WHEN 'madras' THEN 'Chennai' ELSE UPPER(SUBSTR(TRIM(city), 1, 1)) || LOWER(SUBSTR(TRIM(city), 2)) END AS c, COUNT(*)
             FROM customers WHERE email NOT LIKE '%.test' GROUP BY c HAVING COUNT(*) > 100 ORDER BY 2 DESC""")
print(f"   {len(clean)} cities after cleaning (HAVING more than 100 customers): " + ", ".join(f"{c} {n}" for c, n in clean))

print("\n6. window functions")
top = q("""SELECT category, name, rev, rk FROM (
             SELECT p.category, p.name, SUM(i.qty * i.unit_price) AS rev, DENSE_RANK() OVER (PARTITION BY p.category ORDER BY SUM(i.qty * i.unit_price) DESC) AS rk
             FROM o JOIN order_items i ON i.order_id = o.id JOIN products p ON p.id = i.product_id
             WHERE o.status = 'delivered' AND i.qty BETWEEN 1 AND 50 GROUP BY p.id) WHERE rk = 1 ORDER BY rev DESC""")
print("   best product in each category (DENSE_RANK in a subquery): " + "; ".join(f"{c} {n.split()[-1]} ₹{r / 1e5:.0f} lakh" for c, n, r, _ in top[:3]) + " …")
gap = q("""SELECT AVG(g), COUNT(g) FROM (SELECT julianday(order_date) - julianday(LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date)) AS g FROM o) WHERE g IS NOT NULL""")[0]
med = q("""SELECT g FROM (SELECT julianday(order_date) - julianday(LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date)) AS g FROM o) WHERE g IS NOT NULL ORDER BY g LIMIT 1 OFFSET ?""", gap[1] // 2)[0][0]
print(f"   days between a customer’s orders (LAG): mean {gap[0]:.0f}, median {med:.0f}, over {gap[1]:,} gaps")
run = q("""SELECT order_date, total, SUM(total) OVER (PARTITION BY customer_id ORDER BY order_date ROWS UNBOUNDED PRECEDING) FROM (
             SELECT o.customer_id, o.order_date, SUM(i.qty * i.unit_price) AS total FROM o JOIN order_items i ON i.order_id = o.id
             WHERE o.customer_id = 7 AND o.status = 'delivered' GROUP BY o.id) ORDER BY order_date LIMIT 4""")
print("   customer 7, running total (SUM … OVER): " + ", ".join(f"{d[:10]} ₹{t:,.0f} → ₹{s:,.0f}" for d, t, s in run))
first = q("""SELECT channel, COUNT(*) FROM (SELECT channel, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS n FROM o) WHERE n = 1 GROUP BY channel ORDER BY 2 DESC""")
print("   channel of each customer’s first order (ROW_NUMBER = 1): " + ", ".join(f"{c or 'NULL'} {n}" for c, n in first))
