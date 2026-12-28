# Purpose: what happens when the server dies at step 14 of 20? Real processes that are really killed. Three ways: start again from the beginning, save after every step, and save plus a key for every action. Counts how often each step ran and how many mails went out twice.
import json, os, random, sqlite3, subprocess, sys, tempfile
F = os.path.join(tempfile.gettempdir(), "durable.sqlite"); STEPS = 20
def db(): d = sqlite3.connect(F, timeout=10); d.execute("create table if not exists done(step int primary key, result text)"); d.execute("create table if not exists mails(step int, key text)"); d.execute("create table if not exists ran(step int)"); return d
def send_mail(d, step, key=None):                                            # the outside world: remembers keys if it gets one
    if key and d.execute("select 1 from mails where key=?", (key,)).fetchone(): return "already sent"
    d.execute("insert into mails values(?,?)", (step, key)); d.commit(); return "sent"
def worker(way, seed):
    r, d = random.Random(seed), db()
    for s in range(1, STEPS + 1):
        if way != "start again" and d.execute("select 1 from done where step=?", (s,)).fetchone(): continue                # finished earlier: skip
        d.execute("insert into ran values(?)", (s,)); d.commit()
        if r.random() < .05: os._exit(1)                                     # power cut before the action
        res = send_mail(d, s, f"run1-step{s}" if way == "save + key" else None)
        if r.random() < .05: os._exit(1)                                     # power cut after the action, before it's written down
        d.execute("insert or replace into done values(?,?)", (s, res)); d.commit()
if len(sys.argv) > 2: worker(sys.argv[1], int(sys.argv[2])); sys.exit(0)
print(f"{'':14} starts | steps carried out | mails sent | twice or more"); T = 12
for way in ("start again", "save", "save + key"):
    st = ran = mails = twice = 0
    for t in range(T):
        if os.path.exists(F): os.remove(F)
        n = 0
        while subprocess.run([sys.executable, __file__, way, str(1000 * t + n)]).returncode and n < 60: n += 1
        d = db(); st += n + 1; ran += d.execute("select count(*) from ran").fetchone()[0]; m = d.execute("select step, count(*) from mails group by step").fetchall(); mails += sum(c for _, c in m); twice += sum(c > 1 for _, c in m)
    print(f"{way:14} {st / T:6.1f} | {ran / T:17.1f} | {mails / T:10.1f} | {twice / T:6.1f} of 20")
