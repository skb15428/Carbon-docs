# Purpose: is the query right? Comparing the text is no use, two different queries can be equally right. Comparing the results is better, but sometimes a wrong one gives the same number by chance. So run it on several databases with other contents. Eight written queries against known answers.
import sqlite3
from bi import CITY, warehouse
KNOWN = [("paid orders in November", "select count(*) from orders where day like '2026-11%' and status='paid'", {"A": ("select count(id) from orders where status = 'paid' and day >= '2026-11-01' and day <= '2026-11-30'", 1), "B": ("select count(*) from orders where day like '2026-11%'", 0)}), ("city with the most orders", "select city from orders group by city order by count(*) desc limit 1", {"A": ("select city from (select city, count(*) n from orders group by city) order by n desc limit 1", 1), "B": ("select city from orders group by city order by sum(net) desc limit 1", 0), "C": ("select city from customers group by city order by count(*) desc limit 1", 0)}), ("customers who bought in December", "select count(distinct customer_id) from orders where day like '2026-12%'", {"A": ("select count(*) from (select customer_id from orders where day like '2026-12%' group by customer_id)", 1), "B": ("select count(customer_id) from orders where day like '2026-12%'", 0)}), ("highest price, whole rupees", "select cast(max(net) as int) from orders where status='paid'", {"A": ("select cast(max(net) as int) from orders", 0)})]
def small(seed):          # the same tables with other contents: other cities lead, other prices, customers live elsewhere
    import random; db, r = warehouse(seed, n=[30_000, 900, 700][min(seed, 2)]), random.Random(seed)
    if seed:
        for c in CITY: db.execute("update orders set net = net * ? where city = ?", (r.choice([.2, 1, 5]), c)); db.execute("delete from orders where city = ? and id % 10 < ?", (c, r.randrange(9)))
        P = r.sample(CITY, 6); db.execute(f"update customers set city = case city {' '.join(f"when '{a}' then '{b}'" for a, b in zip(CITY, P))} end")
    return db
def same(db, a, b):
    try: return sorted(map(repr, db.execute(a).fetchall())) == sorted(map(repr, db.execute(b).fetchall()))
    except sqlite3.Error: return False
if __name__ == "__main__":
    D = [small(s) for s in range(12)]; t = r1 = rn = n = 0; print("question                          | query | really right | same text | same result, 1 database | 12 databases")
    for q, gold, C in KNOWN:
        for k, (s, ok) in C.items(): x, y, z = s.replace(" ", "") == gold.replace(" ", ""), same(D[0], gold, s), all(same(d, gold, s) for d in D); n += 1; t += x == bool(ok); r1 += y == bool(ok); rn += z == bool(ok); print(f"{q:33} | {k:5} | {'yes' if ok else 'no':12} | {'yes' if x else 'no':9} | {'yes' if y else 'no':23} | {'yes' if z else 'no'}")
    print(f"\njudged rightly: by text {t} of {n}, by one result {r1} of {n}, by twelve {rn} of {n}")
