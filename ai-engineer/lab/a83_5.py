# Purpose: the exercise. A queue for long jobs in a database: a worker borrows a job for a limited time (a lease) and has to report regularly. If it dies, somebody else gets the job. After three deaths the job is put aside, and a budget stops endless ones.
import sqlite3
class Queue:
    def __init__(self, lease=30, tries=3): self.db = sqlite3.connect(":memory:"); self.db.execute("create table job(id integer primary key, task text, state text default 'waiting', worker text, until real default 0, tries int default 0, step int default 0, spent real default 0, budget real)"); self.lease, self.tries = lease, tries
    def add(self, task, budget=10.): return self.db.execute("insert into job(task, budget) values(?,?)", (task, budget)).lastrowid
    def take(self, worker, now):                                              # one single statement, so that two workers never get the same job
        self.db.execute("update job set state='put aside' where state in ('waiting','running') and until<=? and tries>=?", (now, self.tries))
        r = self.db.execute("update job set state='running', worker=?, until=?, tries=tries+1 where id=(select id from job where state in ('waiting','running') and until<=? order by id limit 1) returning id, task, step, tries", (worker, now + self.lease, now)).fetchone(); return r
    def report(self, id, worker, now, step, cost):                            # sign of life + progress; returns False if the job no longer belongs to this worker
        ok = self.db.execute("update job set until=?, step=?, spent=spent+? where id=? and worker=? and state='running' and until>?", (now + self.lease, step, cost, id, worker, now)).rowcount == 1
        if ok and self.db.execute("select spent>budget from job where id=?", (id,)).fetchone()[0]: self.db.execute("update job set state='budget used up' where id=?", (id,)); return False
        return ok
    def finish(self, id, worker, now): return self.db.execute("update job set state='done' where id=? and worker=? and state='running' and until>?", (id, worker, now)).rowcount == 1
    def show(self): return self.db.execute("select task, state, tries, step, round(spent, 1) from job").fetchall()
q = Queue(); [q.add(t) for t in ("report june", "poisoned pdf")]; q.add("endless research", budget=5)
j = q.take("A", 0); print("t=0   A takes", j[1:]); q.report(j[0], "A", 10, 7, 1.2); print("t=10  A reports step 7, then its computer dies"); print("t=20  B takes", q.take("B", 20)[1:], "(the first one still belongs to A)")
k = q.take("C", 41); print("t=41  C takes", k[1:], "→ goes on at step", k[2] + 1); print("t=42  A wakes up and wants to finish it:", q.finish(j[0], "A", 42), "| C finishes it:", q.finish(k[0], "C", 60))
t = 60
while x := q.take("B", t): 
    if x[1] == "poisoned pdf": t += 31; continue                              # every worker dies from it
    s = 0
    while q.report(x[0], "B", t, s := s + 1, .9): t += 5
print("in the end:"); [print("  ", r) for r in q.show()]
