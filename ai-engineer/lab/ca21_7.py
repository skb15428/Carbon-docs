# Purpose: 60 teams on one platform, all their exam cases in the same tables. In one of 40 places in the program somebody forgets “where team = …”. A test that logs in as another team finds it. Better: a database in which you can't forget it. Really tried out with SQLite.
import random, sqlite3
def build():
    r = random.Random(0); d = sqlite3.connect(":memory:"); d.executescript("create table cases(id integer primary key, team int, text text); create table runs(id integer primary key, team int, score real)")
    d.executemany("insert into cases values(?,?,?)", ((i, r.randrange(60), f"secret {i}") for i in range(6000))); d.executemany("insert into runs values(?,?,?)", ((i, r.randrange(60), round(r.random(), 2)) for i in range(3000))); d.commit(); return d
def places(forgotten=(7, 21, 33)):          # 40 queries of the program; in three of them the filter's missing
    L = []
    for i in range(40): t, c = ("cases", "text") if i % 2 else ("runs", "score"); f = "" if i in forgotten else "team = :team and "; L.append((f"place {i}", ["select id, {c} from {t} where {f}id > {n}", "select count(*), max({c}) from {t} where {f}id % {m} = 0", "select id, {c} from {t} where {f}id between {n} and {n} + 900 order by id desc"][i % 3].format(c=c, t=t, f=f, n=i * 20, m=i % 7 + 2)))
    return L
def as_team(d, team):          # each session sees the tables through a window: the same name, only its own lines
    d.executescript("".join(f"drop view if exists temp.{t}; create temp view {t} as select * from main.{t} where team = {int(team)};" for t in ("cases", "runs")))
def intruder(d, L, window):          # logs in as a team that owns nothing: whatever it sees belongs to others
    d.execute("drop view if exists temp.cases"); d.execute("drop view if exists temp.runs"); window and as_team(d, 99); return [n for n, q in L if any(x not in (0, None) for row in d.execute(q, {"team": 99} if ":team" in q else {}) for x in row)]
if __name__ == "__main__":
    d, L = build(), places(); print("40 places in the program, “where team = …” forgotten in 3\n\nleaks found by a test team that owns nothing:", intruder(d, L, False), "\nthe same with a window per session:           ", intruder(d, L, True) or "none, although it's still forgotten in the program")
    as_team(d, 5); a = [d.execute(q, {"team": 5} if ":team" in q else {}).fetchall() for _, q in L]; [d.execute(f"drop view temp.{t}") for t in ("cases", "runs")]; b = [d.execute(q, {"team": 5} if ":team" in q else {}).fetchall() for _, q in places(())]; print("does team 5 still see all of its own? ", a == b)
    r = random.Random(1); print("\nhow many careless places does a look by eye find? (90% per place, 3 of them) all three in", f"{sum(all(r.random() < .9 for _ in range(3)) for _ in range(10_000)) / 10_000:.0%} of the cases; the test team in 100%")
