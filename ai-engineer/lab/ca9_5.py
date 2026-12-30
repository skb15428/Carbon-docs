# Purpose: the same invoice comes by e-mail, by post and once more as a reminder. And the program crashes in the middle. Neither may lead to a double payment. A real little database, 400 deliveries, three crashes, a page that can't be read by anybody.
import hashlib, random, sqlite3
def work(db, D, crash_at=(), tries=3):          # D: list of (file content, fields or None = unreadable); may be started again as often as you like
    db.executescript("create table if not exists seen(file text primary key, state text, tries int default 0); create table if not exists invoice(supplier text, number text, total int, file text, unique(supplier, number)); create table if not exists doubtful(file text, why text)")
    for i, (content, f) in enumerate(D):
        h = hashlib.sha256(content.encode()).hexdigest()[:12]; s = db.execute("select state, tries from seen where file=?", (h,)).fetchone()
        if s and s[0] != "open": continue          # the same file, already dealt with
        db.execute("insert into seen values(?, 'open', 1) on conflict(file) do update set tries = tries + 1", (h,)); db.commit()
        if f is None:
            if (s[1] if s else 0) + 1 >= tries: db.execute("update seen set state='set aside' where file=?", (h,)); db.commit()
            continue
        if i in crash_at: raise RuntimeError("power cut")
        old = db.execute("select total, file from invoice where supplier=? and number=?", (f["supplier"], f["number"])).fetchone()
        with db:          # both or neither
            if not old: db.execute("insert into invoice values(?,?,?,?)", (f["supplier"], f["number"], f["total"], h))
            elif old[0] != f["total"]: db.execute("insert into doubtful values(?,?)", (h, f"number {f['number']} exists with another amount"))
            db.execute("update seen set state='done' where file=?", (h,))
if __name__ == "__main__":
    r = random.Random(1); I = [dict(supplier=f"S{r.randrange(12)}", number=f"INV-{10000 + i}", total=r.randrange(900, 90000)) for i in range(300)]; D = [(f"mail {f}", f) for f in I] + [(f"mail {f}", f) for f in r.sample(I, 40)] + [(f"scan {f}", f) for f in r.sample(I, 55)] + [(f"scan {f} x", {**f, "total": f["total"] + 90}) for f in r.sample(I, 4)] + [("coffee stain", None)]; r.shuffle(D); due = sum(f["total"] for f in I)
    print(f"{len(D)} deliveries, 300 real invoices, ₹{due:,}\nsimply pay everything:        ₹{sum(f['total'] for _, f in D if f):,}"); db = sqlite3.connect(":memory:"); n = 0
    for crash in ((90,), (200,), (280,), (), ()):
        n += 1
        try: work(db, D, crash)
        except RuntimeError as e: print(f"start {n}: crashed at delivery {crash[0]} ({e})")
    q = lambda s: db.execute(s).fetchall(); print(f"after {n} starts:               ₹{q('select sum(total) from invoice')[0][0]:,}, {q('select count(*) from invoice')[0][0]} invoices"); print("states:", dict(q("select state, count(*) from seen group by state")), "| for a person:", q("select why from doubtful")[0][0], f"({q('select count(*) from doubtful')[0][0]} of these)")
