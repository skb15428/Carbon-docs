# Purpose: one useful alert: a simulated day of traffic replayed from real traces, with a real fault at 14:00 (the returns policy drops out of the search index). Which alert rule wakes someone for the fault, and only for the fault?
import json, random, numpy as np
import rag
from b21_1 import answer
from shop import refused, right

rows = json.load(open("/tmp/traces.json"))
hit = [r for r in rows if any(i.startswith("returns-2026") for i in r["ids"]) or any(s.startswith("returns-2026") for s in r["src"])]
keep = rag.PUBLIC.copy(); rag.PUBLIC[:] = keep & np.array([p[1] != "returns-2026" for p in rag.P])   # the fault: one document missing from the index
broken = {}
for r in hit:
    text, _ = answer(r["q"]); broken[r["i"]] = dict(r, answer=text, ok=right(text, r["want"]) if r["kind"] not in ("no answer", "staff") else refused(text), ms=dict(r["ms"]))
rag.PUBLIC[:] = keep
print(f"{len(hit)} of 60 questions touch the returns policy; with it missing, {sum(not b['ok'] for b in broken.values())} of them go wrong "
      f"({sum(refused(b['answer']) for b in broken.values())} now say they don't know)")

def day(seed, fault=None, per_hour=100):
    r = random.Random(seed); out = []
    for h in range(24):
        for _ in range(per_hour):
            x = r.choice(rows); x = broken.get(x["i"], x) if fault is not None and h >= fault else x
            out.append((h + len(out) % per_hour / per_hour, refused(x["answer"]), x["ms"]["chat.request"] * r.lognormvariate(0, .15)))
    return out
def alerts(events, rule):
    fired, last = [], -9
    for k in range(len(events)):
        t = events[k][0]
        if rule(events, k) and t - last >= 1: fired.append(t); last = t                 # at most one page an hour per rule
    return fired
R = {"any “I don't know”": lambda e, k: e[k][1],
     "slowest 5% > 3.5 s (last 100)": lambda e, k: k >= 100 and np.percentile([x[2] for x in e[k - 100:k]], 95) > 3500,
     "“I don't know” > 30% (last 200)": lambda e, k: k >= 200 and np.mean([x[1] for x in e[k - 200:k]]) > .30}
normal = [day(s) for s in range(7)]; bad = day(99, fault=14)
base = np.mean([x[1] for d in normal for x in d]); print(f"on a normal day {base:.0%} of answers are “I don't know” (some rightly: staff and unknown questions)")
print(f"\n{'rule':32} | pages in 7 normal days | on the bad day: first page")
for name, rule in R.items():
    n = sum(len(alerts(d, rule)) for d in normal); f = [t for t in alerts(bad, rule) if t >= 14]
    first = f"{(f[0] - 14) * 60:.0f} min after the fault" if f else "never"
    print(f"{name:32} | {n:12}           | {first}")

canary, seen = [], set()                                                  # known questions with known answers, one per document, asked every 10 minutes
for r in rows:
    d = r["src"][0].split("#")[0] if r["src"] else None
    if r["ok"] and d and d not in seen and r["kind"] == "plain": canary.append(r); seen.add(d)
canary = canary[:6]; print(f"\ncanaries: {len(canary)} known questions ({', '.join(c['src'][0].split('#')[0] for c in canary)}), every 10 minutes; page when one fails twice in a row")
def canary_pages(fault):
    pages, streak = [], 0
    for k in range(24 * 6):
        t = k / 6; res = [broken.get(c["i"], c)["ok"] if fault is not None and t >= fault else c["ok"] for c in canary]
        streak = streak + 1 if not all(res) else 0
        if streak == 2: pages.append(t)
    return pages
print(f"{'canary questions':32} | {sum(len(canary_pages(None)) for _ in range(7)):12}           | {(canary_pages(14)[0] - 14) * 60:.0f} min after the fault" if canary_pages(14) else "never")
