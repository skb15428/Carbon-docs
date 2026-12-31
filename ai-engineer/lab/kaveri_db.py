# kaveri_db.py: builds an invented Kaveri Home shop database in SQLite (customers, products, orders, order items, payments, returns) with the mess real databases have: city spellings, dates in three formats, test accounts, people with two accounts, an order table imported twice in part, split payments, impossible quantities and missing channels. Used by build B27.
import datetime as dt, random, sqlite3
import numpy as np
CITIES = {"Bengaluru": ["Bengaluru", "Bangalore", "bangalore ", "BLR"], "Mumbai": ["Mumbai", "Bombay", "mumbai"], "Pune": ["Pune", "pune", "Poona"],
          "Delhi": ["Delhi", "New Delhi", "delhi "], "Chennai": ["Chennai", "Madras"], "Hyderabad": ["Hyderabad", "hyderabad"]}
CATS = {"furniture": (8_000, 60_000, 1.6), "decor": (400, 4_000, .7), "kitchen": (300, 6_000, .8), "lighting": (900, 9_000, 1.0), "textiles": (500, 7_000, 1.3), "outdoor": (2_000, 25_000, 1.1)}
START, END = dt.date(2025, 1, 1), dt.date(2026, 12, 31)
def fmt_date(d, rng):                                                          # signup dates were typed by three different systems
    r = rng.random()
    return d.isoformat() if r < .6 else d.strftime("%d/%m/%Y") if r < .85 else d.strftime("%-d %b %Y")
def make(path="/tmp/kaveri.db", seed=0, people=2_000):
    rng, nr = random.Random(seed), np.random.default_rng(seed)
    con = sqlite3.connect(path); cur = con.cursor()
    for t in ("customers", "products", "orders", "order_items", "payments", "returns"): cur.execute(f"DROP TABLE IF EXISTS {t}")
    cur.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT, signup_date TEXT)")
    cur.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL)")
    cur.execute("CREATE TABLE orders (id INTEGER, customer_id INTEGER, order_date TEXT, status TEXT, channel TEXT)")   # no key: a legacy table
    cur.execute("CREATE TABLE order_items (order_id INTEGER, product_id INTEGER, qty INTEGER, unit_price REAL)")
    cur.execute("CREATE TABLE payments (order_id INTEGER, amount REAL, method TEXT)")
    cur.execute("CREATE TABLE returns (order_id INTEGER, product_id INTEGER, return_date TEXT, reason TEXT, refund_amount REAL)")
    prods, pid = [], 0
    for cat, (lo, hi, _) in CATS.items():
        for i in range(10):
            pid += 1; price = round(float(np.exp(nr.uniform(np.log(lo), np.log(hi)))), -1); prods.append((pid, f"{cat} item {i + 1}", cat, price))
    cur.executemany("INSERT INTO products VALUES (?,?,?,?)", prods)
    first = ["Asha", "Ravi", "Meera", "Imran", "Leela", "Priya", "Arjun", "Kavya", "Rohan", "Sana", "Vikram", "Neha", "Farhan", "Divya", "Karan", "Anita"]
    last = ["Rao", "Iyer", "Shah", "Khan", "Nair", "Patel", "Menon", "Das", "Gupta", "Reddy", "Joshi", "Singh"]
    accounts, cid = [], 0                                                      # (id, person, propensity, orders per month, signup)
    for p in range(people):
        city = rng.choice(list(CITIES)); name = f"{rng.choice(first)} {rng.choice(last)}"; email = f"{name.lower().replace(' ', '.')}{p}@mail.example"
        signup = START + dt.timedelta(days=rng.randrange(0, 540)); ret = float(nr.beta(1.5, 9)); rate = float(nr.gamma(1.6, .22))
        favour = rng.choice(list(CATS))
        n_acc = 2 if rng.random() < .02 else 1                                 # 2% signed up twice, the second time with capitals in the email
        for a in range(n_acc):
            cid += 1; em = email if a == 0 else email.title()
            cur.execute("INSERT INTO customers VALUES (?,?,?,?,?)", (cid, name, em, rng.choice(CITIES[city]), fmt_date(signup + dt.timedelta(days=60 * a), rng)))
            accounts.append((cid, p, ret, rate / n_acc, signup + dt.timedelta(days=60 * a), favour))
    for t in range(15):                                                        # staff test accounts
        cid += 1; cur.execute("INSERT INTO customers VALUES (?,?,?,?,?)", (cid, f"Test User {t}", f"qa{t}@kaverihome.test", "Pune", START.isoformat()))
        accounts.append((cid, -1, .5, 3.0, START, "decor"))
    oid, orders, items, pays, rets = 0, [], [], [], []
    for acc, person, ret, rate, signup, favour in accounts:
        d = signup
        while True:
            d += dt.timedelta(days=max(1, int(nr.exponential(30 / max(rate, .02)))))
            if d > END: break
            oid += 1; status = "cancelled" if rng.random() < .08 else "delivered"
            channel = None if rng.random() < .05 else rng.choices(["web", "app", "store"], [5, 3, 2])[0]
            when = f"{d.isoformat()} {rng.randrange(8, 23):02}:{rng.randrange(60):02}:00"; orders.append((oid, acc, when, status, channel)); total = 0
            for _ in range(rng.choice([1, 1, 1, 2, 2, 3])):
                cat = favour if rng.random() < .5 else rng.choice(list(CATS)); pr = rng.choice([x for x in prods if x[2] == cat])
                qty = rng.choice([1] * 12 + [2, 2, 3]); qty = 999 if rng.random() < .002 else 0 if rng.random() < .003 else qty   # typos at the till
                items.append((oid, pr[0], qty, pr[3])); total += max(qty, 0) * pr[3] if qty != 999 else pr[3]
                if status == "delivered" and qty and qty != 999 and rng.random() < min(.9, ret * CATS[cat][2] * (1.4 if channel == "app" else 1)):
                    rd = d + dt.timedelta(days=rng.randrange(3, 31))
                    if rd <= END: rets.append((oid, pr[0], rd.isoformat(), rng.choice(["damaged", "not as shown", "changed mind", "wrong size"]), qty * pr[3]))
            if status == "delivered":
                if rng.random() < .06: a = round(total * rng.uniform(.3, .7), 2); pays += [(oid, a, "card"), (oid, round(total - a, 2), "upi")]   # split payment
                else: pays.append((oid, total, rng.choice(["card", "upi", "cash"])))
    dup = [o for o in orders if rng.random() < .01]                            # part of one day’s import ran twice
    cur.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", orders + dup); cur.executemany("INSERT INTO order_items VALUES (?,?,?,?)", items)
    cur.executemany("INSERT INTO payments VALUES (?,?,?)", pays); cur.executemany("INSERT INTO returns VALUES (?,?,?,?,?)", rets)
    con.commit(); return con
if __name__ == "__main__":
    con = make()
    for t in ("customers", "products", "orders", "order_items", "payments", "returns"): print(t, con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
