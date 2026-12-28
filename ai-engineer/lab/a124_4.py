# Purpose: where do conversations live? The obvious way: one JSON text per conversation: read it, add something, write it back. What happens if two tabs write at the same time? Against a table with one line per message. Really run with SQLite and 8 threads.
import json, sqlite3, tempfile, threading
F = tempfile.mktemp(); N, K = 8, 25
def db(): d = sqlite3.connect(F, timeout=20, isolation_level=None); d.execute("pragma journal_mode=wal"); return d
d = db(); d.executescript("create table blob(id text primary key, msgs text); insert into blob values('c1', '[]'); create table message(conv text, seq int, role text, text text, state text, tokens int, version text, primary key(conv, seq))")
def as_blob(w):
    d = db()
    for i in range(K): m = json.loads(d.execute("select msgs from blob where id = 'c1'").fetchone()[0]); m.append([w, i]); d.execute("update blob set msgs = ? where id = 'c1'", (json.dumps(m),))
def as_rows(w):
    d = db()
    for i in range(K):
        while True:
            s = d.execute("select coalesce(max(seq), 0) + 1 from message where conv = 'c1'").fetchone()[0]
            try: d.execute("insert into message values('c1', ?, 'user', ?, 'done', 12, 'v12')", (s, f"{w}-{i}")); break
            except sqlite3.IntegrityError: pass          # somebody else had this number: take the next one
def go(f): T = [threading.Thread(target=f, args=(w,)) for w in range(N)]; [t.start() for t in T]; [t.join() for t in T]
if __name__ == "__main__":
    go(as_blob); go(as_rows); a = len(json.loads(d.execute("select msgs from blob").fetchone()[0])); b, s = d.execute("select count(*), max(seq) from message").fetchone(); print(f"{N} writers, {K} messages each = {N * K}\none JSON text per conversation: {a} left, {N * K - a} lost without an error\none line per message:           {b} left, numbered 1 to {s} without a gap")
    d.execute("insert into message values('c2', 1, 'user', 'How long can I return a kettle?', 'done', 9, 'v12'), ('c2', 2, 'assistant', 'You have 45', 'running', 4, 'v12')"); print("\nafter a crash in the middle of an answer:", d.execute("select role, text, state from message where conv = 'c2' order by seq").fetchall()); d.execute("update message set state = 'broken off' where state = 'running'"); print("the question's saved, the answer's marked when the server starts again:", d.execute("select state from message where conv = 'c2' and seq = 2").fetchone()[0])
