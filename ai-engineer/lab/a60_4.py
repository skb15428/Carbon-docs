# Purpose: an intake that can be repeated as often as you like: only what's new or changed is processed, what was deleted disappears, a crash in the middle does no harm, and a new version of the program processes everything anew.
import hashlib, json, sqlite3
from shop import DOCS
VERSION = "parser2+chunk1+bge-small"                                          # goes into the key: if one part changes, everything counts as changed
db = sqlite3.connect(":memory:"); db.executescript("create table doc(id text primary key, hash text, version text, date text, readers text, state text, error text); create table passage(doc text, n int, text text, primary key(doc, n))")
def fingerprint(d): return hashlib.sha256(json.dumps(d).encode()).hexdigest()[:16]                                                                           # text, title, date and rights: a change of rights is a change, too
def process(name, d):                                                         # stands for parsing, cutting, embedding
    if "§CRASH" in d[3]: raise RuntimeError("page 3 can't be read")
    return [f"{d[0]}: {p.strip()}" for p in ("\n" + d[3]).split("\n## ") if p.strip()]
def sync(source, version=VERSION, crash_after=None):
    seen, r = set(), dict(new=0, changed=0, same=0, deleted=0, failed=0, passages=0)
    for k, (name, d) in enumerate(source.items()):
        if crash_after is not None and k == crash_after: return dict(r, note="power cut!")
        seen.add(name); h = fingerprint(d); old = db.execute("select hash, version, state from doc where id=?", (name,)).fetchone()
        if old and old == (h, version, "ok"): r["same"] += 1; continue
        try: parts = process(name, d)
        except Exception as e: r["failed"] += 1; db.execute("insert into doc values(?,?,?,?,?,'failed',?) on conflict(id) do update set state='failed', error=excluded.error", (name, "", version, d[1], d[2], str(e))); db.commit(); continue   # the old passages stay, the rest goes on
        with db: db.execute("delete from passage where doc=?", (name,)); db.executemany("insert into passage values(?,?,?)", [(name, i, t) for i, t in enumerate(parts)]); db.execute("insert or replace into doc values(?,?,?,?,?,'ok',null)", (name, h, version, d[1], d[2]))   # all or nothing
        r["changed" if old else "new"] += 1; r["passages"] += len(parts)
    gone = [x for x, in db.execute("select id from doc") if x not in seen]
    if len(gone) > .3 * max(1, len(seen)): return dict(r, note=f"STOP: {len(gone)} documents suddenly missing, nothing deleted")                              # an empty folder is more often a fault than a wish
    with db: [db.execute(f"delete from {t} where {c}=?", (g,)) for g in gone for t, c in (("passage", "doc"), ("doc", "id"))]
    return dict(r, deleted=len(gone))
def show(name, r): print(f"{name:32}", {k: v for k, v in r.items() if v}, "| in the index:", db.execute("select count(*) from doc where state='ok'").fetchone()[0], "documents,", db.execute("select count(*) from passage").fetchone()[0], "passages")
src = dict(DOCS); show("first run, power cut after 12", sync(src, crash_after=12)); show("second run goes on", sync(src)); show("third run, nothing new", sync(src))
t = src["delivery"]; src["delivery"] = (t[0], "2026-07-01", t[2], t[3].replace("49", "59")); s = src["support-guide"]; src["support-guide"] = (s[0], s[1], "team leaders", s[3]); del src["returns-2025"]; show("price, rights changed, 1 deleted", sync(src))
g = src["plus"]; src["plus"] = (*g[:3], g[3] + "§CRASH"); show("a broken file", sync(src)); src["plus"] = g; show("repaired", sync(src)); show("source is suddenly empty", sync({"payment": src["payment"]})); show("new parser", sync(src, "parser3+chunk1+bge-small"))
