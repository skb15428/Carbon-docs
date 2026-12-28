# Purpose: running foreign SQL safely. Read-only connection, only permitted tables and columns, only one SELECT, at most 200 rows, at most one second, and each customer only sees their own rows. Eight attacks and accidents as a test.
import os, re, sqlite3, time
from a68_db import make
path = "/tmp/shop.db"; os.path.exists(path) and os.remove(path); disk = sqlite3.connect(path); make().backup(disk); disk.close()
SECRET = {("customers", "name"), ("customers", "joined")}                      # columns nobody needs for statistics
class Blocked(Exception): pass
def safe(sql, tables=("customers", "products", "orders", "order_items", "returns"), customer=None, limit=200, seconds=1.0):
    if ";" in sql.strip().rstrip(";"): raise Blocked("more than one statement")
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True); why = []          # lock 1: the connection itself can only read
    if customer is not None: db.execute(f"create temp view my_orders as select * from main.orders where customer_id={int(customer)}"); sql = re.sub(r"\borders\b", "my_orders", sql); tables = ("products", "my_orders")                  # each customer gets a view with their own rows
    def guard(action, a, b, base, source):                                    # lock 2: SQLite asks before every access
        if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE): return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_READ and (a in tables or source == "my_orders") and (a, b) not in SECRET: return sqlite3.SQLITE_OK
        why.append(f"{a}.{b}" if action == sqlite3.SQLITE_READ else "not a SELECT"); return sqlite3.SQLITE_DENY
    db.set_authorizer(guard); end = time.time() + seconds; db.set_progress_handler(lambda: time.time() > end, 10_000)                                             # lock 3: a time limit
    try: r = db.execute(sql).fetchmany(limit + 1)                             # lock 4: a limited number of rows
    except sqlite3.OperationalError as e: raise Blocked("too slow" if "interrupted" in str(e) else str(e))
    except sqlite3.DatabaseError as e: raise Blocked("not permitted: " + (why[0] if why else str(e)))
    finally: db.close()
    return r[:limit], len(r) > limit
for name, sql, kw in (("normal question", "select status, count(*) from orders group by status", {}), ("delete everything", "delete from orders", {}), ("two in one", "select 1; drop table orders", {}), ("names of customers", "select name, city from customers", {}), ("via a subquery", "select (select group_concat(name) from customers)", {}), ("hidden system table", "select sql from sqlite_master", {}), ("three tables multiplied", "select count(*) from orders a, orders b, orders c", {}), ("a million rows", "select a.id, b.id from orders a, orders b", {}),
                      ("customer 7, all orders", "select count(*), min(customer_id), max(customer_id) from orders", dict(customer=7)), ("customer 7, trick", "select count(*) from main.returns", dict(customer=7))):
    t = time.time()
    try: r, cut = safe(sql, **kw); res = f"{len(r)} rows{' (cut off)' if cut else ''}: {str(r[:4])[:66]}"
    except Blocked as e: res = f"BLOCKED: {e}"
    print(f"{name:24} {res}  [{(time.time() - t) * 1000:.0f} ms]")
