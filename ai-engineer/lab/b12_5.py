# Purpose: solution to the exercise: when one file changes, only it is cut and embedded again; staff-only texts never reach a customer; an old version is never used once a newer one exists.
import hashlib, numpy as np
from b12_1 import FOLDER, by_heading, load, write_folder
from lab import embed
class Store:
    def __init__(s): s.seen, s.parts, s.V, s.embedded = {}, {}, {}, 0
    def sync(s, docs):
        for d in docs:
            h = hashlib.sha256(repr(sorted(d.items())).encode()).hexdigest()
            if s.seen.get(d["name"]) == h: continue
            P = by_heading(d); s.parts[d["name"]] = P; s.V[d["name"]] = embed([f"{p[1]['title']}: {p[2]}\n{p[3]}" for p in P]); s.seen[d["name"]] = h; s.embedded += len(P)
        for n in set(s.seen) - {d["name"] for d in docs}: del s.seen[n], s.parts[n], s.V[n]          # deleted files disappear too
    def search(s, q, who="customer", k=4):
        newest = {}
        for P in s.parts.values(): t = P[0][1]["title"].replace(" (old version)", ""); newest[t] = max(newest.get(t, ""), P[0][1]["date"])
        e = embed([q], kind="query")[0]; c = [(float(v @ e), p) for n, P in s.parts.items() for p, v in zip(P, s.V[n]) if (who == "staff" or p[1]["for"] == "all") and p[1]["date"] == newest[p[1]["title"].replace(" (old version)", "")]]
        return [p for _, p in sorted(c, key=lambda x: -x[0])[:k]]
if __name__ == "__main__":
    write_folder(); S = Store(); S.sync(load()); first = S.embedded; f = f"{FOLDER}/delivery.md"; t = open(f).read(); open(f, "w").write(t.replace("## ", "## Note\nNew courier from March.\n## ", 1)); S.sync(load()); print(f"first time {first} parts embedded; after changing one file: {S.embedded - first} more")
    staff = [p for P in S.parts.values() for p in P if p[1]["for"] != "all"]; q = staff[0][3][:60]; assert all(p[1]["for"] == "all" for p in S.search(q)) and any(p[1]["for"] != "all" for p in S.search(q, "staff"))
    assert all("old version" not in p[1]["title"] for q in ("How long do I have to send back a mixer?", "return window days") for p in S.search(q)); open(f, "w").write(t); print("staff texts and old versions never reach a customer; everything right")
