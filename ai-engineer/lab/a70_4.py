# Purpose: "please delete everything about me". A person's traces lie in more places than the source. Deletes in all of them, proves it by searching, and writes a record that itself contains nothing personal. First run: only the source is deleted.
import hashlib, sqlite3
def fresh():
    db = sqlite3.connect(":memory:"); db.executescript("""create table source(id text, person text, text text); create table passages(id integer primary key, doc text, person text, text text, vec text); create virtual table words using fts5(text, person unindexed);
create table answer_cache(question text, answer text, docs text); create table question_log(at text, person text, question text, answer text, docs text); create table eval_set(question text, expected text, person text); create table backup(taken text, person text, text text); create table audit(at text, action text, subject text, detail text);""")
    for i, (p, t) in enumerate([("asha", "Complaint of Asha K., Baner Road: mixer smoked, burn on the hand."), ("asha", "Asha K. received 3,000 rupees of goodwill."), ("ravi", "Ravi M. asked about the warranty of his kettle.")]):
        db.execute("insert into source values(?,?,?)", (f"t{i}", p, t)); db.execute("insert into passages(doc, person, text, vec) values(?,?,?,?)", (f"t{i}", p, t, "0.1 0.2")); db.execute("insert into words values(?,?)", (t, p)); db.execute("insert into backup values(?,?,?)", ("2026-06-01", p, t))
    db.execute("insert into answer_cache values('any burns this month?', 'Yes: Asha K. burnt her hand.', 't0')"); db.execute("insert into question_log values('2026-06-02', 'agent7', 'what happened to Asha K.?', 'Her mixer smoked.', 't0,t1')"); db.execute("insert into eval_set values('Who got goodwill?', 'Asha K., 3,000 rupees', 'asha')"); return db
def traces(db, name):                                                         # proof: search the name in every text column of every table, not only where we expect it
    out = {}
    for t, in db.execute("select name from sqlite_master where type='table' and name not like 'words_%'").fetchall():
        cols = [c[1] for c in db.execute(f"pragma table_info({t})")]; n = db.execute(f"select count(*) from {t} where " + " or ".join(f"\"{c}\" like ?" for c in cols), [f"%{name}%"] * len(cols)).fetchone()[0]
        if n: out[t] = n
    return out
def forget(db, person, name, places):
    docs = [d for d, in db.execute("select id from source where person=? union select doc from passages where person=?", (person, person))]; like = f"%{name}%"; done = {}
    STEPS = {"source": ("delete from source where person=?", (person,)), "passages": ("delete from passages where person=? or text like ?", (person, like)), "words": ("delete from words where person=? or text like ?", (person, like)), "answer_cache": ("delete from answer_cache where answer like ? or " + (" or ".join("docs like ?" for _ in docs) or "0"), (like, *[f"%{d}%" for d in docs])),
             "question_log": ("update question_log set question='[deleted]', answer='[deleted]' where question like ? or answer like ? or " + (" or ".join("docs like ?" for _ in docs) or "0"), (like, like, *[f"%{d}%" for d in docs])), "eval_set": ("delete from eval_set where person=? or expected like ?", (person, like)), "backup": ("delete from backup where person=?", (person,))}
    with db:
        for p in places: done[p] = db.execute(*STEPS[p]).rowcount
        db.execute("insert into audit values('2026-07-01', 'erasure', ?, ?)", (hashlib.sha256(("salt" + person).encode()).hexdigest()[:12], str(done)))                 # who and what, but without the name
    return done
for title, places in (("only the source", ["source"]), ("source and index", ["source", "passages", "words"]), ("everywhere", ["source", "passages", "words", "answer_cache", "question_log", "eval_set", "backup"])):
    db = fresh(); before = sum(traces(db, "asha").values()); forget(db, "asha", "Asha", places); left = traces(db, "asha"); print(f"{title:18} traces before {before}, left {sum(left.values())}: {left or 'none'}")
print("\nRavi is still there:", traces(db, "ravi")); print("record:", db.execute("select * from audit").fetchone())
