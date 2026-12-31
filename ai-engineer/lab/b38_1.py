# Purpose: step 1: 100 rapid questions across Volumes 1 to 3, drawn from this book's own interview questions: spread over every module in proportion to its size, short answers preferred, the same 100 every run. Written out as a drill sheet with the answers folded away.
import collections, random
from bookdata import load, words
T = [t for t in load() if t["volume"] <= 3 and t["page"]]
pool = {}
for t in T:
    for g, q, a in t["page"]["qa"]:
        if g != "Leading" and words(a) <= 25: pool.setdefault(t["module"], []).append((t["n"], t["t"], q, a))
mods = sorted(pool, key=lambda m: [int(x) for x in m.split(".")]); total = sum(len(v) for v in pool.values())
share = {m: max(1, round(100 * len(pool[m]) / total)) for m in mods}
while sum(share.values()) > 100: share[max(share, key=share.get)] -= 1
while sum(share.values()) < 100: share[max(share, key=lambda m: len(pool[m]) / share[m])] += 1
R = random.Random(38); D = [x for m in mods for x in R.sample(pool[m], share[m])]
if __name__ == "__main__":
    print(f"{len(T)} pages in Volumes 1–3, {sum(len(t['page']['qa']) for t in T):,} questions; {total:,} with answers of 25 words or fewer, from {len(mods)} modules")
    print(f"100 drawn in proportion: " + ", ".join(f"{m} {share[m]}" for m in mods))
    print(f"answers: median {sorted(words(a) for *_, a in D)[50]} words; at 30 seconds a question, the whole set takes {100 * 30 // 60} minutes\n")
    for n, t, q, a in D[::20]: print(f"  [{n} {t}] {q}\n      → {a}")
    with open("/tmp/b38/drills.md", "w") as f:
        f.write("# 100 rapid questions, Volumes 1–3\n\n")
        for i, (n, t, q, a) in enumerate(D, 1): f.write(f"{i}. **{q}** ({n} {t})\n   <details><summary>answer</summary>{a}</details>\n\n")
    print(f"\nwritten: /tmp/b38/drills.md ({len(D)} questions)")
