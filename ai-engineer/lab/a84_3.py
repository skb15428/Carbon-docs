# Purpose: an approval takes until tomorrow morning. Does a program have to wait that long? Compares what 1,000 waiting cases cost as processes, threads and rows in a table; and shows a run that ends completely and is continued by another process after the "yes".
import json, os, sqlite3, subprocess, sys, tempfile, threading, time
rss = lambda pid="self": int(next(l for l in open(f"/proc/{pid}/status") if l.startswith("VmRSS")).split()[1]) / 1024
F = os.path.join(tempfile.mkdtemp(), "wait.db"); db = sqlite3.connect(F); db.execute("create table runs(id text primary key, state text, waits_for text, answer text, until real)")
def program():                                                               # this is the whole agent: it reads its state, goes on, and ends whenever it has to wait
    return '''
import json, os, sqlite3, sys, time
db = sqlite3.connect(sys.argv[1]); id = sys.argv[2]; r = db.execute("select state, answer from runs where id=?", (id,)).fetchone(); s = json.loads(r[0]) if r else {"done": [], "order": 1042}
if "looked up" not in s["done"]: s["done"].append("looked up")
if r is None: db.execute("insert into runs values(?,?,?,null,?)", (id, json.dumps(s), "refund 9,900 for order 1042?", time.time() + 86400)); db.commit(); print(f"process {os.getpid()}: looked up, needs a yes, saved, ends"); sys.exit()
if r[1] is None: print(f"process {os.getpid()}: still no answer, ends"); sys.exit()
s["done"].append("paid" if r[1] == "yes" else "refused, customer told"); db.execute("update runs set state=?, waits_for=null where id=?", (json.dumps(s), id)); db.commit(); print(f"process {os.getpid()}: answer is {r[1]!r}, state from yesterday: {s['done'][:-1]}, now: {s['done'][-1]}")
'''
go = lambda: print("  " + subprocess.run([sys.executable, "-c", program(), F, "case-7"], capture_output=True, text=True).stdout.strip())
print("one case over the night:"); go(); go(); db.execute("update runs set answer='yes' where id='case-7'"); db.commit(); print("  09:12 Meena clicks “yes”"); go()
P = [subprocess.Popen([sys.executable, "-c", "import time, json, sqlite3; time.sleep(60)"]) for _ in range(20)]; time.sleep(1.5); per = sum(rss(p.pid) for p in P) / 20; [p.kill() for p in P]
a = rss(); ev = threading.Event(); T = [threading.Thread(target=ev.wait, daemon=True) for _ in range(1000)]; [t.start() for t in T]; th = rss() - a; ev.set()
size = os.path.getsize(F); db.executemany("insert into runs values(?,?,?,null,?)", [(f"w{i}", json.dumps({"done": ["looked up"], "order": i, "history": "x" * 2000}), "refund?", 0) for i in range(1000)]); db.commit(); disk = (os.path.getsize(F) - size) / 1e6
print(f"\n1,000 waiting cases:\n  as processes  {per * 1000 / 1024:6.1f} GB of memory (measured {per:.0f} MB each), gone after a restart\n  as threads    {th / 1024:6.2f} GB, gone after a restart\n  as rows       {disk / 1000:6.3f} GB on the disk, survive everything")
