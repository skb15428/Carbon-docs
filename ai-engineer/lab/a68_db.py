# a68_db.py: order data of the invented shop as a SQLite database, with 24 questions and the right SQL. Practice data for questions over databases.
import random, sqlite3, datetime as dt
from shop import P
def make(path=":memory:"):
    r = random.Random(7); db = sqlite3.connect(path); db.executescript("""
create table customers(id integer primary key, name text, city text, level text, joined date);
create table products(code text primary key, kind text, price integer, stock integer);
create table orders(id integer primary key, customer_id integer references customers(id), ordered_on date, status text, pay_method text);
create table order_items(order_id integer references orders(id), product_code text references products(code), qty integer, unit_price integer);
create table returns(id integer primary key, order_id integer references orders(id), product_code text, returned_on date, reason text, refund integer);""")
    cities, names = ["Pune", "Mumbai", "Nagpur", "Bengaluru", "Delhi", "Nashik"], ["Asha", "Ravi", "Meena", "Imran", "Lata", "Vikram", "Sana", "Arjun", "Divya", "Kabir"]
    for i in range(1, 121): db.execute("insert into customers values(?,?,?,?,?)", (i, f"{r.choice(names)} {chr(65 + i % 26)}.", r.choices(cities, [6, 4, 2, 3, 3, 2])[0], r.choices(["Silver", "Gold", "Platinum"], [7, 2, 1])[0], str(dt.date(2024, 1, 1) + dt.timedelta(r.randrange(800)))))
    for c, (kind, _, price, *_) in P.items(): db.execute("insert into products values(?,?,?,?)", (c, kind, int(price.replace(",", "")), r.randrange(0, 90)))
    codes = list(P); rid = 0
    for o in range(1, 901):
        day = dt.date(2026, 1, 1) + dt.timedelta(r.randrange(181)); st = r.choices(["delivered", "shipped", "packed", "cancelled"], [80, 8, 5, 7])[0]; db.execute("insert into orders values(?,?,?,?,?)", (o, r.randrange(1, 121), str(day), st, r.choices(["UPI", "card", "COD"], [6, 3, 1])[0]))
        for c in r.sample(codes, r.choices([1, 2, 3], [6, 3, 1])[0]):
            price = db.execute("select price from products where code=?", (c,)).fetchone()[0]; q = r.choices([1, 2, 3], [8, 1, 1])[0]; db.execute("insert into order_items values(?,?,?,?)", (o, c, q, price))
            if st == "delivered" and r.random() < (.18 if c == "HB-6" else .07): rid += 1; db.execute("insert into returns values(?,?,?,?,?,?)", (rid, o, c, str(day + dt.timedelta(r.randrange(3, 40))), r.choice(["defective", "wrong item", "changed mind", "damaged"]), price * q))
    db.commit(); return db
SCHEMA = """customers(id, name, city, level, joined)
products(code, kind, price, stock)
orders(id, customer_id, ordered_on, status, pay_method)
order_items(order_id, product_code, qty, unit_price)
returns(id, order_id, product_code, returned_on, reason, refund)"""
Q = [("How many customers do we have?", "select count(*) from customers"), ("How many customers live in Pune?", "select count(*) from customers where city='Pune'"), ("How many Gold members are there?", "select count(*) from customers where level='Gold'"), ("Which product is the most expensive?", "select code from products order by price desc limit 1"), ("What is the average price of our products?", "select avg(price) from products"), ("Which products are out of stock or have fewer than 10 pieces left?", "select code from products where stock<10"),
     ("How many orders were placed in May 2026?", "select count(*) from orders where ordered_on>='2026-05-01' and ordered_on<'2026-06-01'"), ("How many orders were cancelled?", "select count(*) from orders where status='cancelled'"), ("How many orders were paid by UPI?", "select count(*) from orders where pay_method='UPI'"), ("How many orders were paid in cash?", "select count(*) from orders where pay_method='COD'"), ("How many items were returned because they were defective?", "select count(*) from returns where reason='defective'"), ("How much money did we refund in total?", "select sum(refund) from returns"),
     ("How many customers per city?", "select city, count(*) from customers group by city"), ("Which product was returned most often?", "select product_code from returns group by product_code order by count(*) desc limit 1"), ("How many pieces of the MX-410 did we sell?", "select sum(qty) from order_items i join orders o on o.id=i.order_id where product_code='MX-410' and status<>'cancelled'"), ("What was our revenue in June 2026?", "select sum(qty*unit_price) from order_items i join orders o on o.id=i.order_id where ordered_on like '2026-06%' and status<>'cancelled'"), ("Which city brought the most revenue?", "select city from customers c join orders o on o.customer_id=c.id join order_items i on i.order_id=o.id where status<>'cancelled' group by city order by sum(qty*unit_price) desc limit 1"), ("How many customers have never ordered?", "select count(*) from customers where id not in (select customer_id from orders)"),
     ("How many orders did customers from Mumbai place?", "select count(*) from orders o join customers c on c.id=o.customer_id where city='Mumbai'"), ("What is the return rate of the HB-6?", "select 1.0*(select count(*) from returns where product_code='HB-6')/(select count(*) from order_items i join orders o on o.id=i.order_id where product_code='HB-6' and status='delivered')"), ("Who are our three best customers by revenue?", "select name from customers c join orders o on o.customer_id=c.id join order_items i on i.order_id=o.id where status<>'cancelled' group by c.id order by sum(qty*unit_price) desc limit 3"), ("How many orders are still open?", "select count(*) from orders where status in ('packed','shipped')"), ("How many active customers do we have?", "select count(distinct customer_id) from orders where ordered_on>='2026-04-01' and status<>'cancelled'"), ("What is the average order value?", "select avg(v) from (select sum(qty*unit_price) v from order_items i join orders o on o.id=i.order_id where status<>'cancelled' group by o.id)")]
def rows(db, sql): return db.execute(sql).fetchall()
def same(a, b): norm = lambda R: sorted(tuple(round(float(x), 2) if isinstance(x, (int, float)) else str(x) for x in r) for r in R); a, b = norm(a), norm(b); return a == b or (len(a) == len(b) > 0 and all(set(y) <= set(x) for x, y in zip(a, b)))     # additional columns do no harm
if __name__ == "__main__":
    db = make(); print({t: rows(db, f"select count(*) from {t}")[0][0] for t in ("customers", "products", "orders", "order_items", "returns")}); [print(q, "→", rows(db, s)[:6]) for q, s in Q]
