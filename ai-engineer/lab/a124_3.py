# Purpose: a report takes three minutes. Nobody keeps a web connection open for that. Order → number → fetch it later. A queue in SQLite with several workers, of which one crashes in the middle: is each report made exactly once?
import sqlite3, tempfile, threading, time, uuid
F = tempfile.mktemp()
def db(): d = sqlite3.connect(F, timeout=10, isolation_level=None); d.execute("pragma journal_mode=wal"); return d
db().execute("create table job(id text primary key, key text unique, input text, state text default 'waiting', worker text, until real default 0, tries int default 0, result text)")
def order(text, key):          # returns the number at once (in the web: 202); the same key again gives the same number
    d = db(); i = uuid.uuid4().hex[:8]; d.execute("insert or ignore into job(id, key, input) values(?,?,?)", (i, key, text)); return d.execute("select id from job where key = ?", (key,)).fetchone()[0]
def take(d, w, lease=.4): return d.execute("update job set state = 'running', worker = ?, until = ?, tries = tries + 1 where id = (select id from job where state = 'waiting' or (state = 'running' and until < ?) limit 1) returning id, input, tries", (w, time.time() + lease, time.time())).fetchone()          # whoever has no longer reported before `until` loses the job
DONE = []
def worker(w, crash=False):
    d = db()
    for _ in range(200):
        j = take(d, w)
        if not j: time.sleep(.02); continue
        if crash: return          # power cut in the middle of the third job
        time.sleep(.05); DONE.append(j[0]); d.execute("update job set state = 'done', result = ? where id = ? and worker = ?", (j[1].upper(), j[0], w)); crash = crash or (w == "C" and len(DONE) > 6)
        if d.execute("select count(*) from job where state != 'done'").fetchone()[0] == 0: return
if __name__ == "__main__":
    ids = [order(f"report {i}", f"asha-{i}") for i in range(20)]; assert order("report 3", "asha-3") == ids[3]; print("20 orders, one of them clicked twice: still", db().execute("select count(*) from job").fetchone()[0], "jobs; the number comes back at once:", ids[0]); T = [threading.Thread(target=worker, args=(w,)) for w in "ABC"]; t = time.time(); [x.start() for x in T]; [x.join() for x in T]
    r = db().execute("select state, count(*), max(tries) from job group by state").fetchall(); print(f"three workers, C crashes in the middle: after {time.time() - t:.1f} s {r[0][1]} {r[0][0]}, one was taken {r[0][2]} times; results made {len(DONE)}, different ones {len(set(DONE))}")
    print("status for the person:", db().execute("select id, state, result from job where id = ?", (ids[7],)).fetchone())
