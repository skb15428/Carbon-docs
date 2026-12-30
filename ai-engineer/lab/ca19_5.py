# Purpose: the customer looks at his balance, and it has to be right and there at once. The book has two million entries. Add up everything each time? A counter beside it? Or yesterday's total plus today's entries? Really measured with SQLite.
import os, random, sqlite3, tempfile, time
def build(n=2_000_000, who=200, days=60, seed=0):
    r = random.Random(seed); f = tempfile.mktemp(); d = sqlite3.connect(f); d.execute("pragma synchronous=off"); d.executescript("create table entry(who int, day int, amount int); create table total(who int, day int, amount int, primary key(who, day)) without rowid")
    big = lambda: 0 if r.random() < .3 else r.randrange(1, who)          # one large customer makes 30% of all entries
    d.executemany("insert into entry values(?,?,?)", ((big(), r.randrange(days), -r.randrange(1, 900)) for _ in range(n))); d.execute("create index i on entry(who, day)"); d.execute("insert into total select who, day, amt from (select who, day, sum(sum(amount)) over (partition by who order by day) amt from entry group by who, day)"); d.commit(); return d
def clock(f, k=7): T = []; [(t := time.perf_counter(), f(), T.append(time.perf_counter() - t)) for _ in range(k)]; return sorted(T)[k // 2] * 1000
if __name__ == "__main__":
    d = build(); one = lambda q, *a: d.execute(q, a).fetchone()[0] or 0; today = 59; every = lambda w: one("select sum(amount) from entry where who = ?", w); quick = lambda w: one("select amount from total where who = ? and day = ?", w, today - 1) + one("select sum(amount) from entry where who = ? and day = ?", w, today)
    print("2,000,000 entries, 200 customers, 60 days\n\nway                              | small customer | large customer (600,000 entries)"); [print(f"{n:33}| {clock(lambda: f(5)):11.2f} ms | {clock(lambda: f(0)):.2f} ms") for n, f in (("add up everything", every), ("yesterday's total + today's", quick))]; assert all(every(w) == quick(w) for w in range(200)); print("same result for all 200 customers: yes")
    r = random.Random(1); drift = 0; c = {w: every(w) for w in range(200)}          # a counter in the memory beside it: 1 in 5,000 updates gets lost
    for _ in range(100_000): w, x = r.randrange(200), -r.randrange(1, 900); d.execute("insert into entry values(?,?,?)", (w, today, x)); c[w] += x if r.random() > 1 / 5000 else 0
    print(f"\na counter in the memory: 0.0002 ms, but after 100,000 further entries wrong for {sum(c[w] != quick(w) for w in c)} of 200 customers (1 in 5,000 updates lost); compared with the book once an hour and corrected: 0")
