# Purpose: a small vector store in SQLite that is enough for many products: filter first, then compare exactly; change, delete, a customer who can never see another one's texts. Then the time with 200,000 passages from 400 customers.
import json, sqlite3, time, numpy as np
from lab import embed
class Store:
    def __init__(s, path=":memory:"):
        s.db = sqlite3.connect(path); s.db.execute("create table if not exists p(tenant text not null, doc text, part int, text text, meta text, model text, vec blob, primary key(tenant, doc, part)) without rowid")      # one customer's rows lie side by side
    def put(s, tenant, doc, parts, vecs, meta={}, model="bge-small-1.5"):     # a new version replaces the old one completely, in one transaction
        with s.db: s.db.execute("delete from p where tenant=? and doc=?", (tenant, doc)); s.db.executemany("insert into p values(?,?,?,?,?,?,?)", [(tenant, doc, i, t, json.dumps(meta), model, np.asarray(v, np.float32).tobytes()) for i, (t, v) in enumerate(zip(parts, vecs))])
    def delete(s, tenant, doc):
        with s.db: return s.db.execute("delete from p where tenant=? and doc=?", (tenant, doc)).rowcount
    def search(s, tenant, q, k=3, where="", args=(), model="bge-small-1.5"):  # the customer is not a filter that one can forget: without him there is no search
        rows = s.db.execute(f"select doc, part, vec from p where tenant=? and model=? {where and 'and ' + where}", (tenant, model, *args)).fetchall()
        if not rows: return []
        S = np.frombuffer(b"".join(r[2] for r in rows), np.float32).reshape(len(rows), -1) @ q; best = np.argsort(-S)[:k]
        return [(rows[i][0], round(float(S[i]), 2), s.db.execute("select text from p where tenant=? and doc=? and part=?", (tenant, *rows[i][:2])).fetchone()[0]) for i in best]
s = Store(); T = {("asha", "returns"): ["Goods may be sent back within 30 days.", "Refunds arrive within five days."], ("asha", "delivery"): ["We deliver in Pune within two days."], ("bina", "returns"): ["Returns are only possible within 7 days."]}
for (ten, doc), parts in T.items(): s.put(ten, doc, parts, embed(parts), {"year": 2025 if doc == "returns" else 2026})
q = embed(["how long can I send it back?"], kind="query")[0]
print("asha:      ", s.search("asha", q, 1)); print("bina:      ", s.search("bina", q, 1)); print("only 2026: ", s.search("asha", q, 1, "json_extract(meta,'$.year') = ?", (2026,)))
new = ["Goods may be sent back within 45 days."]; s.put("asha", "returns", new, embed(new), {"year": 2026}); print("changed:   ", s.search("asha", q, 2)); print("deleted:   ", s.delete("asha", "returns"), "passage,", s.search("asha", q, 1))
rng = np.random.default_rng(0); size = np.maximum(1, (200_000 * (w := 1 / np.arange(1, 401) ** .7) / w.sum()).astype(int)); t = time.perf_counter()
for i, n in enumerate(size): v = rng.normal(size=(n, 384)); s.put(f"c{i}", "all", ["…"] * n, v / np.linalg.norm(v, axis=1, keepdims=True))
print(f"\n{size.sum():,} passages from 400 customers stored in {time.perf_counter() - t:.0f} s; largest {size.max():,}, middle {int(np.median(size))}")
for name, i in (("largest customer", 0), ("middle customer ", 200)): t = time.perf_counter(); [s.search(f"c{i}", q) for _ in range(20)]; print(f"{name}: {(time.perf_counter() - t) / 20 * 1000:5.1f} ms per question, always exact")
