# Purpose: at the end of the month the bill has to be right. 20,000 answers, and the usual trouble: messages arrive twice, a worker crashes in the middle, some get lost. A simple counter against a book in which nothing's ever changed (SQLite, really run). And: how do you find what's missing?
import os, random, sqlite3, tempfile
def events(n=20000, seed=0): r = random.Random(seed); return [(f"req-{i}", r.choice(["kite", "milo", "zara"]), int(r.lognormvariate(6.5, .8)), int(r.lognormvariate(5, .7))) for i in range(n)]
price = lambda i, o: i * 80 + o * 400          # millionths of a rupee, whole numbers
def deliver(E, seed=1, lost=.002, twice=.03): r = random.Random(seed); q = [e for e in E if r.random() > lost]; q += [e for e in q if r.random() < twice]; r.shuffle(q); return q          # as message services do it: at least once, in any order, now and then a gap
class Counter:
    def __init__(s, f): s.d = sqlite3.connect(f); s.d.executescript("create table if not exists total(who text primary key, amount integer)")
    def add(s, e, crash=False): s.d.execute("insert into total values(?, ?) on conflict(who) do update set amount = amount + excluded.amount", (e[1], price(e[2], e[3]))); s.d.commit(); return not crash          # crash: it's written, but nobody has confirmed the message, so it comes again
    def sum(s): return dict(s.d.execute("select who, amount from total"))
class Ledger:
    def __init__(s, f): s.d = sqlite3.connect(f); s.d.executescript("create table if not exists entry(id text primary key, who text, tin integer, tout integer, price_in integer, price_out integer, amount integer, kind text)")
    def add(s, e, crash=False, kind="use"): s.d.execute("insert or ignore into entry values(?,?,?,?,?,?,?,?)", (e[0], e[1], e[2], e[3], 80, 400, price(e[2], e[3]), kind)); s.d.commit(); return not crash          # the same request number a second time: nothing happens
    def sum(s): return dict(s.d.execute("select who, sum(amount) from entry group by who"))
def run(K, E):
    f = tempfile.mktemp(); b = K(f); r = random.Random(2)
    for e in deliver(E):
        while not b.add(e, crash=r.random() < .01): pass
    return b
if __name__ == "__main__":
    E = events(); true = {}; [true.__setitem__(e[1], true.get(e[1], 0) + price(e[2], e[3])) for e in E]; A, B = run(Counter, E), run(Ledger, E); a, b = A.sum(), B.sum(); print("20,000 answers; 3% of the messages arrive twice, 1% after a crash again, 0.2% get lost\n     | right     | counter              | book"); [print(f"{w} | ₹{true[w] / 1e6:8.2f} | ₹{a[w] / 1e6:8.2f} ({a[w] / true[w] - 1:+.1%}) | ₹{b[w] / 1e6:8.2f} ({b[w] / true[w] - 1:+.2%})") for w in true]
    have = {x for x, in B.d.execute("select id from entry")}; miss = [e for e in E if e[0] not in have]; print(f"\ncompared with the gateway's log: {len(miss)} request numbers are missing, ₹{sum(price(e[2], e[3]) for e in miss) / 1e6:.2f}"); [B.add(e, kind="late") for e in miss]; print("entered later, difference now: ₹", sum(B.sum().values()) - sum(true.values()))
    B.add(("fix-1", "kite", -1000, 0), kind="credit note"); print("a mistake is never changed, it gets an entry of its own:", B.d.execute("select id, who, amount, kind from entry where kind = 'credit note'").fetchone())
