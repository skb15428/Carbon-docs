# Purpose: every task starts in a fresh world, or all of them in the same one? The same agent, the same 24 tasks: fresh database each time, one database for all, and the same in reverse order. Plus: how long does it take to put things back?
import sqlite3, time
from desk import TASKS, agent, world
KW = dict(examples=True, hints=True, long=True)
def fresh(): return [bool(c(db, a)) for q, _, c in TASKS for a, _, db in [agent(q, **KW)]]
def shared(order):
    db = world(); ok = {}
    for i in order: q, _, c = TASKS[i]; a, _, _ = agent(q, db=db, **KW); ok[i] = bool(c(db, a))
    return [ok[i] for i in range(24)]
if __name__ == "__main__":
    F, S, B = fresh(), shared(range(24)), shared(range(23, -1, -1)); print(f"fresh world for each task:  {sum(F)} of 24\none world, in order:        {sum(S)} of 24\none world, in reverse:      {sum(B)} of 24")
    print("\ntasks whose result depends on what ran before:"); [print(f"  fresh {'✓' if f else '✗'}  in order {'✓' if s else '✗'}  reverse {'✓' if b else '✗'}   {t[0]}") for f, s, b, t in zip(F, S, B, TASKS) if not f == s == b]
    big = sqlite3.connect(":memory:"); big.execute("create table orders(id integer primary key, name text, price int)"); big.executemany("insert into orders(name, price) values(?, ?)", ((f"Customer {i}", i) for i in range(200000))); big.commit()
    t = time.perf_counter(); [world() for _ in range(100)]; a = (time.perf_counter() - t) / 100; t = time.perf_counter(); copy = sqlite3.connect(":memory:"); big.backup(copy); b = time.perf_counter() - t
    t = time.perf_counter(); big.execute("savepoint start"); big.execute("update orders set price = 0 where id < 50"); big.execute("rollback to start"); big.execute("release start"); c = time.perf_counter() - t
    print(f"\nputting back: build a small world anew {a * 1000:.1f} ms | copy 200,000 rows {b * 1000:.0f} ms | undo a transaction {c * 1000:.2f} ms")
