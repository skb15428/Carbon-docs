# Purpose: a fact store that can be corrected. Every fact has a subject, a source and a period in which it holds. A new value ends the old one instead of overwriting it; unused things fade; deleting really deletes. Answers "now" and "in March".
import sqlite3
from datetime import date, timedelta
class Memory:
    ONE = {"city", "employer", "diet", "car", "answer_style"}                 # only one of these can hold at a time; others (friend, allergy) may have several
    def __init__(self): self.db = sqlite3.connect(":memory:"); self.db.execute("create table fact(id integer primary key, person text, key text, value text, source text, since text, until text, used text, uses int default 0)")
    def learn(self, person, key, value, source, day):
        same = self.db.execute("select id from fact where person=? and key=? and lower(value)=lower(?) and until is null", (person, key, value)).fetchone()
        if same: return "known already"
        old = self.db.execute("select id, value from fact where person=? and key=? and until is null", (person, key)).fetchone() if key in self.ONE else None
        if old: self.db.execute("update fact set until=? where id=?", (day, old[0]))
        self.db.execute("insert into fact(person, key, value, source, since, used) values(?,?,?,?,?,?)", (person, key, value, source, day, day)); return f"replaces “{old[1]}”" if old else "new"
    def recall(self, person, day, keys=None):                                 # what holds on this day?
        R = self.db.execute("select id, key, value from fact where person=? and since<=? and (until is null or until>?)", (person, day, day)).fetchall(); R = [r for r in R if not keys or r[1] in keys]
        self.db.executemany("update fact set used=max(used, ?), uses=uses+1 where id=?", [(day, r[0]) for r in R if keys]); return {(r[1], r[2]) for r in R}
    def fade(self, day, days=90): lim = (date.fromisoformat(day) - timedelta(days=days)).isoformat(); n = self.db.execute("update fact set until=? where until is null and key like 'plan%' and used<?", (day, lim)).rowcount; return n
    def forget(self, person, key=None): return self.db.execute("delete from fact where person=?" + (" and key=?" if key else ""), (person, key) if key else (person,)).rowcount
m = Memory()
for day, key, value in (("2026-01-04", "city", "Pune"), ("2026-01-04", "employer", "a bank"), ("2026-01-09", "diet", "vegetarian"), ("2026-02-02", "car", "red Swift"), ("2026-02-05", "plan: holiday budget", "40,000 rupees"), ("2026-04-28", "city", "Nashik"), ("2026-05-02", "city", "nashik"), ("2026-05-01", "employer", "an insurance company"), ("2026-05-20", "car", "electric Tiago"), ("2026-06-02", "diet", "fish and vegetables, no meat"), ("2026-06-27", "friend with peanut allergy", "Meena")): print(f"{day}  {key:26} = {value:28} → {m.learn('lata', key, value, 'said by herself', day)}")
now = lambda d, k: sorted(v for _, v in m.recall("lata", d, {k})); print("\ncity now:", now("2026-06-30", "city"), "| city in March:", now("2026-03-10", "city"), "| diet in May:", now("2026-05-10", "diet"))
print("faded after 90 days without use:", m.fade("2026-06-30"), "(the holiday budget)"); print("in use on 30 June:", len(m.recall("lata", "2026-06-30")), "facts, in the store:", m.db.execute("select count(*) from fact").fetchone()[0])
print("“forget the thing about Meena”:", m.forget("lata", "friend with peanut allergy"), "deleted | “delete everything”:", m.forget("lata"), "deleted, left:", m.db.execute("select count(*) from fact").fetchone()[0])
