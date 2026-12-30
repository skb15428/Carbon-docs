# cityweb.py: an invented web about ten invented towns. The question: where should Kaveri Home open its next shop? 60 facts (10 towns × 6 things), 420 pages: offices, newspapers, blogs, old pages, and copies that repeat somebody else's mistake. Used by case study A11.
import re, numpy as np
TOWN = ["Arvapur", "Belgao", "Chandrol", "Devgiri", "Elampet", "Fatehnag", "Gondvali", "Harikot", "Ilkapur", "Jamwadi"]
THING = {"population": ("{t} has {v} thousand inhabitants.", 180, 2400, "How many people live in {t}?"), "rent": ("Shop rent in {t} is about {v} rupees per square foot a month.", 60, 420, "What does shop rent cost in {t}?"), "income": ("The average household in {t} earns {v} thousand rupees a month.", 22, 95, "How much do households in {t} earn?"), "rivals": ("There are {v} kitchenware shops in {t}.", 3, 60, "How many kitchenware shops are there in {t}?"), "growth": ("{t} grew by {v} percent in the last five years.", 2, 34, "How fast is {t} growing?"), "transport": ("The courier needs {v} hours from Pune to {t}.", 4, 60, "How long does a delivery from Pune to {t} take?")}
KIND = {"office": .02, "newspaper": .08, "blog": .28}          # how often a statement is wrong
def world(seed=0): r = np.random.default_rng(seed); return {(t, k): int(r.integers(lo, hi)) for t in TOWN for k, (_, lo, hi, _) in THING.items()}
def pages(seed=0, n=420):          # [dict(id, kind, origin, year, text, says={(town, thing): value})]
    r = np.random.default_rng(seed + 1); W, P = world(seed), []
    while len(P) < n:
        i = len(P); u = r.random()
        if u < .55 and i > 60:          # a copy: same content, other address. Curious numbers (often the wrong ones) are copied most
            O = [q for q in P if not q["copy"] and q["kind"] != "office"]; w = np.array([1 + 7 * (q["kind"] == "blog") * any(v != W[c] for c, v in q["says"].items()) + 5 * sum(z["origin"] == q["id"] for z in P if z["copy"]) for q in O], float); P.append(dict(O[int(r.choice(len(O), p=w / w.sum()))], id=i, copy=True)); continue
        kind = str(r.choice(["office", "newspaper", "blog"], p=[.12, .38, .5])); year = int(r.choice([2026, 2025, 2021], p=[.55, .3, .15])); t = str(r.choice(TOWN)); T = [t] if r.random() < .6 else [t, str(r.choice(TOWN))]; S = {}
        for x in dict.fromkeys(T):
            for k in r.choice(list(THING), int(r.integers(1, 5)), replace=False): v = W[x, k]; bad = r.random() < KIND[kind] + (.45 if year == 2021 else 0); S[x, str(k)] = max(1, int(v * r.choice([.5, .7, .8, 1.25, 1.5, 2]))) if bad else v
        P.append(dict(id=i, kind=kind, origin=i, year=year, copy=False, says=S, text=f"({year}) " + " ".join(THING[k][0].format(t=x, v=v) for (x, k), v in S.items())))
    return P
def cell(q): return next(((t, k) for t in TOWN for k, (*_, w) in THING.items() if w.format(t=t) == q), None)
def index(P): from lab import embed; return embed([p["text"] for p in P])
def search(q, P, V, k=5): from lab import embed; return [P[i] for i in np.argsort(-(V @ embed([q], kind="query")[0]))[:k]]
if __name__ == "__main__": P = pages(); print(len(P), "pages,", sum(p["copy"] for p in P), "copies,", sum(len(p["says"]) for p in P), "statements,", f"{np.mean([v != world()[c] for p in P for c, v in p['says'].items()]):.0%} wrong;", "facts with no page at all:", sum(all(c not in p["says"] for p in P) for c in world()))
