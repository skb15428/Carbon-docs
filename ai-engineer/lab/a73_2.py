# Purpose: when does an agent stop? Looks at how the 24 runs ended, builds three brakes into the loop (step limit, the same call again, budget) and shows what each one saves.
from collections import Counter
from desk import TASKS, agent, num
runs = [(t, c, *agent(t, limit=12)) for t, _, c in TASKS]                    # the plain agent, up to 12 steps
def end(a, tr): return "answered" if a else "ran into the limit"
print("limit 12, how did it end?", dict(Counter(end(a, tr) for _, _, a, tr, _ in runs)), "| done:", sum(bool(c(db, a)) for _, c, a, _, db in runs)); same = lambda x, y: x[0] == y[0] and (num(x[1]) or x[1]) == (num(y[1]) or y[1])
def cut(tr, a, rule):                                                         # after how many calls would the brake have pulled?
    for i in range(1, len(tr) + 1):
        if rule(tr[:i]): return i
    return len(tr) + (a != "")
rules = {"no brake but 12 steps": lambda tr: False, "at most 6 steps": lambda tr: len(tr) >= 6, "same call twice": lambda tr: any(same(tr[-1], x) for x in tr[:-1]), "both": lambda tr: len(tr) >= 6 or any(same(tr[-1], x) for x in tr[:-1])}
print(f"\n{'brake':24} model calls | runs stopped | of these it would have managed after all")
for name, r in rules.items(): n = [cut(tr, a, r) for _, _, a, tr, _ in runs]; hit = [k < len(tr) + (a != "") for k, (_, _, a, tr, _) in zip(n, runs)]; print(f"{name:24} {sum(n):11} | {sum(hit):12} | {sum(h and bool(c(db, a)) for h, (_, c, a, _, db) in zip(hit, runs)):3}")
print("\nlongest runs:"); [print(f"  {t[:44]:44} {len(tr):2} calls: {' '.join(x[0] for x in tr[:9])} …") for t, _, a, tr, _ in sorted(runs, key=lambda r: -len(r[3]))[:3]]
