# Purpose: a refund must not be paid twice. The network sometimes loses the answer although the money is already on its way; the agent sees "time-out" and tries again. Compares a tool without and with a key that makes repeating harmless.
import hashlib, random, sqlite3
def bank(): db = sqlite3.connect(":memory:"); db.execute("create table payments(id integer primary key, order_id int, amount int, key text unique)"); return db
def refund_plain(db, order, amount, net): db.execute("insert into payments(order_id, amount) values(?,?)", (order, amount)); net(); return "paid"
def refund_safe(db, order, amount, net):
    key = hashlib.sha256(f"refund:{order}:{amount}".encode()).hexdigest()[:16]        # the same intention gives the same key: made by the program, not by the model
    old = db.execute("select id from payments where key=?", (key,)).fetchone()
    if old: return f"already paid (payment {old[0]}), nothing done again"
    db.execute("insert into payments(order_id, amount, key) values(?,?,?)", (order, amount, key)); net(); return "paid"
def day(tool, n=5000, lost=.02, tries=3):
    r, db = random.Random(0), bank()
    def net():                                                                # the money is on its way, but the answer gets lost
        if r.random() < lost: raise TimeoutError
    for order in range(n):
        for _ in range(tries):
            try: tool(db, order, 1200, net); break
            except TimeoutError: continue                                     # what an agent does: try again
    total, orders = db.execute("select count(*), count(distinct order_id) from payments").fetchone(); return total, orders
print("5,000 refunds of 1,200 rupees, 2% of the answers get lost, up to 3 tries")
for name, t in (("without a key", refund_plain), ("with a key", refund_safe)): total, orders = day(t); print(f"  {name:14} payments {total:,} for {orders:,} orders   paid twice or more: {total - orders:3}   = {(total - orders) * 1200:9,} rupees too much")
db = bank(); ok = lambda: None; print("\nthe agent calls the safe tool twice:", refund_safe(db, 1071, 1599, ok), "|", refund_safe(db, 1071, 1599, ok)); print("two real refunds for one order (two items)? Then the key needs the item as well:", hashlib.sha256(b"refund:1071:item2:1599").hexdigest()[:16])
